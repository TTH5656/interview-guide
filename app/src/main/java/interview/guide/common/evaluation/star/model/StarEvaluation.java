package interview.guide.common.evaluation.star.model;

import java.util.List;

public record StarEvaluation(
    StarElements elements,
    List<StarRuleResult> rules,
    Integer ruleScore,
    Integer llmScore,
    int finalScore,
    double alpha,
    boolean conflict,
    Strategy strategy,
    String degradeReason,
    String ruleVersion,
    String promptVersion,
    boolean answerTruncated
) {
  public enum Strategy {
    FUSED, LLM_ONLY, RULE_ONLY, DEGRADED
  }
}
