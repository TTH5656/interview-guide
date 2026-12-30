package interview.guide.common.evaluation.star;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.core.io.Resource;
import org.springframework.util.Assert;
import org.springframework.validation.annotation.Validated;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

@Validated
@ConfigurationProperties("app.star")
public record StarEvaluationProperties(
    boolean enabled,
    double alpha,
    @Min(0) @Max(100) int conflictThreshold,
    double lowConfidence,
    double invalidEvidenceConfidenceCap,
    @Min(2) @Max(32000) int maxAnswerChars,
    Set<String> eligibleTypes,
    Set<String> eligibleCategories,
    @NotBlank String ruleVersion,
    @NotBlank String promptVersion,
    Resource extractionSystemPrompt,
    Resource extractionUserPrompt,
    @NotEmpty @Valid List<Rule> rules
) {
  public record Rule(@NotBlank String code, double weight, boolean enabled) {}

  public StarEvaluationProperties {
    Assert.isTrue(alpha >= 0 && alpha <= 1, "app.star.alpha 必须在 [0, 1]");
    Assert.isTrue(lowConfidence >= 0 && lowConfidence <= 1,
        "app.star.low-confidence 必须在 [0, 1]");
    Assert.isTrue(invalidEvidenceConfidenceCap >= 0 && invalidEvidenceConfidenceCap <= 1,
        "app.star.invalid-evidence-confidence-cap 必须在 [0, 1]");
    eligibleTypes = eligibleTypes == null ? Set.of() : Set.copyOf(eligibleTypes);
    eligibleCategories = eligibleCategories == null ? Set.of() : Set.copyOf(eligibleCategories);
    rules = rules == null ? List.of() : List.copyOf(rules);
    Set<String> codes = new HashSet<>();
    for (Rule rule : rules) {
      Assert.isTrue(codes.add(rule.code()), "STAR 规则重复: " + rule.code());
      Assert.isTrue(Double.isFinite(rule.weight()) && rule.weight() > 0,
          "STAR 规则权重必须是有限正数: " + rule.code());
    }
  }
}
