package interview.guide.common.evaluation.star;

import interview.guide.common.evaluation.QaRecord;
import interview.guide.common.evaluation.star.model.StarElements;
import interview.guide.common.evaluation.star.model.StarEvaluation;
import interview.guide.common.evaluation.star.rule.StarRuleEngine;
import interview.guide.common.log.ErrorLogSanitizer;
import io.micrometer.core.instrument.MeterRegistry;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.stereotype.Service;

import java.util.concurrent.TimeUnit;

@Slf4j
@Service
@RequiredArgsConstructor
@EnableConfigurationProperties(StarEvaluationProperties.class)
public class StarEvaluationPipeline {
  private final StarEvaluationProperties properties;
  private final StarEligibilityResolver eligibility;
  private final StarElementExtractionService extractor;
  private final StarEvidenceValidator validator;
  private final StarRuleEngine engine;
  private final StarFusionService fusion;
  private final MeterRegistry metrics;

  public StarEvaluation evaluateIfEligible(ChatClient client, String sessionId, QaRecord qa,
                                           QaRecord parent, String baseline, Integer llmScore) {
    if (!eligibility.eligible(qa, parent)) {
      return null;
    }
    return evaluate(client, sessionId, qa, parent, baseline, llmScore, false);
  }

  /** 独立实验由接口服务校验开关；允许研究者指定任意题型作为对照。 */
  public StarEvaluation evaluateSample(ChatClient client, QaRecord qa, Integer llmScore) {
    return evaluate(client, "offline", qa, null, null, llmScore, true);
  }

  private StarEvaluation evaluate(ChatClient client, String sessionId, QaRecord qa,
                                  QaRecord parent, String baseline, Integer llmScore,
                                  boolean offline) {
    long start = System.nanoTime();
    String answer = StarElementExtractionService.prefix(qa.userAnswer(), properties.maxAnswerChars());
    StarElements elements = null;
    StarRuleEngine.Result rules = null;
    try {
      var raw = extractor.extract(client, qa, answer, parent, baseline);
      elements = validator.validate(answer, raw);
      rules = engine.evaluate(qa.question(), answer, elements);
    } catch (RuntimeException e) {
      if (elements == null) {
        metrics.counter("app.star.extraction.failures").increment();
      }
      log.warn("STAR 评测降级: sessionId={}, questionIndex={}, stage={}",
          sessionId, qa.questionIndex(), elements == null ? "extract" : "rules",
          ErrorLogSanitizer.forLogging(e));
    }
    StarEvaluation result = fusion.fuse(elements, rules, llmScore, offline,
        answer.length() < qa.userAnswer().length());
    long elapsed = System.nanoTime() - start;
    metrics.timer("app.star.evaluation", "strategy", result.strategy().name())
        .record(elapsed, TimeUnit.NANOSECONDS);
    if (result.ruleScore() != null && llmScore != null) {
      metrics.summary("app.star.score.gap").record(Math.abs(result.ruleScore() - llmScore));
    }
    log.info("STAR sessionId={}, questionIndex={}, strategy={}, reason={}, rule={}, llm={}, "
            + "final={}, conflict={}, elapsedMs={}", sessionId, qa.questionIndex(),
        result.strategy(), result.degradeReason(), result.ruleScore(), llmScore,
        result.finalScore(), result.conflict(), TimeUnit.NANOSECONDS.toMillis(elapsed));
    return result;
  }
}
