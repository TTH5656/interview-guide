package interview.guide.modules.star;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

import java.util.List;

public record StarEvaluateRequest(
    @NotBlank @Size(max = 2000) String question,
    @NotBlank @Size(max = 32000) String answer,
    @Size(max = 100) String type,
    @Size(max = 100) String category,
    @Size(max = 1500) String referenceAnswer,
    @Size(max = 20) List<@NotBlank @Size(max = 200) String> keyPoints,
    @Size(max = 1000) String scoringRubric,
    @Min(0) @Max(100) Integer llmScore,
    @Size(max = 100) String llmProvider
) {}
