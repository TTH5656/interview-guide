package interview.guide.modules.interview.model;

import interview.guide.common.evaluation.star.model.StarEvaluation;

import java.time.LocalDateTime;
import java.util.List;

/**
 * 面试详情DTO
 */
public record InterviewDetailDTO(
    Long id,
    String sessionId,
    Integer totalQuestions,
    String status,
    String evaluateStatus,
    String evaluateError,
    Integer overallScore,
    String sourceType,
    Long knowledgeBaseId,
    String overallFeedback,
    LocalDateTime createdAt,
    LocalDateTime completedAt,
    List<Object> questions,
    List<String> strengths,
    List<String> improvements,
    List<Object> referenceAnswers,
    List<AnswerDetailDTO> answers
) {
    /**
     * 答案详情DTO
     */
    public record AnswerDetailDTO(
        Integer questionIndex,
        String question,
        String category,
        String userAnswer,
        Integer score,
        String feedback,
        String referenceAnswer,
        List<String> keyPoints,
        LocalDateTime answeredAt,
        StarEvaluation starEvaluation
    ) {
      public AnswerDetailDTO(Integer questionIndex, String question, String category,
                             String userAnswer, Integer score, String feedback, String referenceAnswer,
                             List<String> keyPoints, LocalDateTime answeredAt) {
        this(questionIndex, question, category, userAnswer, score, feedback, referenceAnswer,
            keyPoints, answeredAt, null);
      }
    }
}
