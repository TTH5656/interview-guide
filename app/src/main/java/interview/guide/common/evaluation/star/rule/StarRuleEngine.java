package interview.guide.common.evaluation.star.rule;

import interview.guide.common.evaluation.star.StarEvaluationProperties;
import interview.guide.common.evaluation.star.model.StarElements;
import interview.guide.common.evaluation.star.model.StarRuleResult;
import interview.guide.common.evaluation.star.rule.StarRuleContext.Match;
import interview.guide.common.log.ErrorLogSanitizer;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.function.Function;

@Slf4j
@Component
public class StarRuleEngine {

  private final double lowConfidence;
  private final List<WeightedRule> enabled;

  public StarRuleEngine(StarEvaluationProperties properties) {
    lowConfidence = properties.lowConfidence();
    enabled = properties.rules().stream()
        .filter(StarEvaluationProperties.Rule::enabled)
        .map(rule -> new WeightedRule(Rule.resolve(rule.code()), rule.weight()))
        .toList();
  }

  public Result evaluate(String question, String answer, StarElements elements) {
    var context = new StarRuleContext(question, answer, elements, lowConfidence);
    var results = new ArrayList<StarRuleResult>(enabled.size());
    BigDecimal weighted = BigDecimal.ZERO;
    BigDecimal totalWeight = BigDecimal.ZERO;
    for (WeightedRule entry : enabled) {
      StarRuleResult result = entry.evaluate(context);
      results.add(result);
      if (result.applicable()) {
        BigDecimal weight = BigDecimal.valueOf(result.weight());
        weighted = weighted.add(weight.multiply(BigDecimal.valueOf(result.satisfaction())));
        totalWeight = totalWeight.add(weight);
      }
    }
    Integer score = totalWeight.signum() == 0 ? null
        : weighted.movePointRight(2).divide(totalWeight, 0, RoundingMode.HALF_UP).intValueExact();
    return new Result(score, List.copyOf(results));
  }

  public record Result(Integer score, List<StarRuleResult> rules) {}

  private record WeightedRule(Rule rule, double weight) {
    StarRuleResult evaluate(StarRuleContext context) {
      Match match;
      try {
        match = rule.evaluator.apply(context);
      } catch (RuntimeException e) {
        log.error("STAR 规则执行失败: code={}", rule, ErrorLogSanitizer.forLogging(e));
        match = Match.notApplicable("规则计算异常，未计入总分");
      }
      return new StarRuleResult(rule.name(), rule.label, rule.name().toLowerCase(Locale.ROOT),
          weight, match.satisfaction(), match.applicable(), match.explanation(), match.quotes());
    }
  }

  private enum Rule {
    COMPLETENESS("完整性", StarRuleContext::completeness),
    SPECIFICITY("具体性", StarRuleContext::specificity),
    SUBJECTIVITY("主体性", StarRuleContext::subjectivity),
    QUANTIFICATION("量化性", StarRuleContext::quantification),
    LOGIC("逻辑性", StarRuleContext::logic),
    RELEVANCE("相关性", StarRuleContext::relevance);

    private final String label;
    private final Function<StarRuleContext, Match> evaluator;

    Rule(String label, Function<StarRuleContext, Match> evaluator) {
      this.label = label;
      this.evaluator = evaluator;
    }

    static Rule resolve(String code) {
      for (Rule rule : values()) {
        if (rule.name().equals(code)) {
          return rule;
        }
      }
      throw new IllegalArgumentException("app.star.rules 启用了未知规则: " + code);
    }
  }
}
