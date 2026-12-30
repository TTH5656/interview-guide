package interview.guide.common.evaluation.star.model;

import java.util.List;

public record StarRuleResult(
    String code,
    String label,
    String dimension,
    double weight,
    double satisfaction,
    boolean applicable,
    String explanation,
    List<String> evidenceQuotes
) {}
