package interview.guide.common.evaluation.star;

import interview.guide.common.evaluation.star.model.StarElements;
import interview.guide.common.evaluation.star.model.StarEvaluation;
import interview.guide.common.evaluation.star.model.StarEvaluation.Strategy;
import interview.guide.common.evaluation.star.rule.StarRuleEngine;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.List;

@Service
@RequiredArgsConstructor
public class StarFusionService {
  private final StarEvaluationProperties properties;

  StarEvaluation fuse(StarElements elements, StarRuleEngine.Result result, Integer llm,
                      boolean offline, boolean truncated) {
    Integer rule = result == null ? null : result.score();
    Strategy strategy;
    String reason = null;
    int score;
    boolean conflict = false;
    if (rule != null && llm != null) {
      strategy = Strategy.FUSED;
      conflict = Math.abs(rule - llm) >= properties.conflictThreshold();
      score = BigDecimal.valueOf(properties.alpha()).multiply(BigDecimal.valueOf(rule - llm))
          .add(BigDecimal.valueOf(llm)).setScale(0, RoundingMode.HALF_UP).intValueExact();
    } else if (rule != null) {
      strategy = Strategy.RULE_ONLY;
      score = rule;
      reason = offline ? "LLM_SCORE_NOT_PROVIDED" : "LLM_UNAVAILABLE";
    } else if (llm != null) {
      strategy = Strategy.LLM_ONLY;
      score = llm;
      reason = elements == null ? "EXTRACTION_FAILED"
          : result == null ? "RULE_FAILED" : "NO_APPLICABLE_RULES";
    } else {
      strategy = Strategy.DEGRADED;
      score = 0;
      reason = "BOTH_FAILED";
    }
    return new StarEvaluation(elements, result == null ? List.of() : result.rules(), rule, llm,
        score, properties.alpha(), conflict, strategy, reason, properties.ruleVersion(),
        properties.promptVersion(), truncated);
  }
}
