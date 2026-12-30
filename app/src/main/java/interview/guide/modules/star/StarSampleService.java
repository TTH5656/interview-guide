package interview.guide.modules.star;

import interview.guide.common.ai.LlmProviderRegistry;
import interview.guide.common.evaluation.QaRecord;
import interview.guide.common.evaluation.star.StarEvaluationPipeline;
import interview.guide.common.evaluation.star.StarEvaluationProperties;
import interview.guide.common.evaluation.star.model.StarEvaluation;
import interview.guide.common.exception.BusinessException;
import interview.guide.common.exception.ErrorCode;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class StarSampleService {
  private final StarEvaluationProperties properties;
  private final LlmProviderRegistry providers;
  private final StarEvaluationPipeline pipeline;

  public StarEvaluation evaluate(StarEvaluateRequest request) {
    if (!properties.enabled()) {
      throw new BusinessException(ErrorCode.FORBIDDEN, "STAR 评测未开启");
    }
    var reference = new QaRecord.StarReference(
        request.referenceAnswer(), request.keyPoints(), request.scoringRubric());
    var qa = new QaRecord(0, request.question(), request.category(), request.answer(),
        false, null, request.type(), reference);
    return pipeline.evaluateSample(providers.getChatClientOrDefault(request.llmProvider()),
        qa, request.llmScore());
  }
}
