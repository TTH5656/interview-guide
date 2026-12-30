package interview.guide.modules.voiceinterview.service;

import interview.guide.common.evaluation.EvaluationReport;
import interview.guide.modules.voiceinterview.model.VoiceInterviewEvaluationEntity;
import interview.guide.modules.voiceinterview.repository.VoiceInterviewEvaluationRepository;
import interview.guide.modules.voiceinterview.repository.VoiceInterviewSessionRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.databind.ObjectMapper;

import java.util.Optional;

/** 评估在事务外完成；同一会话的重评、异步重试均覆盖唯一的评估记录。 */
@Slf4j
@Service
@RequiredArgsConstructor
public class VoiceEvaluationPersistenceService {

  private final VoiceInterviewSessionRepository sessionRepository;
  private final VoiceInterviewEvaluationRepository evaluationRepository;
  private final ObjectMapper objectMapper;

  @Transactional
  public void saveReport(Long sessionId, EvaluationReport report) {
    getOrCreate(sessionId).ifPresent(entity -> {
      entity.setOverallScore(report.overallScore());
      entity.setOverallFeedback(report.overallFeedback());
      entity.setQuestionEvaluationsJson(objectMapper.writeValueAsString(report.questionDetails()));
      entity.setStrengthsJson(objectMapper.writeValueAsString(report.strengths()));
      entity.setImprovementsJson(objectMapper.writeValueAsString(report.improvements()));
      entity.setReferenceAnswersJson(objectMapper.writeValueAsString(report.referenceAnswers()));
      evaluationRepository.save(entity);
      log.info("语音评估结果已保存: sessionId={}, score={}", sessionId, entity.getOverallScore());
    });
  }

  @Transactional
  public void saveEmpty(Long sessionId) {
    getOrCreate(sessionId).ifPresent(entity -> {
      entity.setOverallScore(null);
      entity.setOverallFeedback("本次语音面试未形成有效对话记录，暂无可评估内容。");
      entity.setQuestionEvaluationsJson("[]");
      entity.setStrengthsJson("[]");
      entity.setImprovementsJson("[\"请先完成至少一轮有效问答后再生成评估。\"]");
      entity.setReferenceAnswersJson("[]");
      evaluationRepository.save(entity);
      log.info("语音空评估结果已保存: sessionId={}", sessionId);
    });
  }

  private Optional<VoiceInterviewEvaluationEntity> getOrCreate(Long sessionId) {
    // 锁定会话而非评估行：首次保存时评估行尚不存在；评估期间已删除的会话不再写入。
    return sessionRepository.findByIdForUpdate(sessionId).map(session -> {
      var entity = evaluationRepository.findBySessionId(sessionId)
          .orElseGet(() -> VoiceInterviewEvaluationEntity.builder().sessionId(sessionId).build());
      entity.setInterviewerRole(session.getRoleType());
      entity.setInterviewDate(session.getStartTime());
      return entity;
    });
  }
}
