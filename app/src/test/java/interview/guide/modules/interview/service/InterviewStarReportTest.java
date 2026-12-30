package interview.guide.modules.interview.service;

import interview.guide.common.evaluation.star.model.StarElement;
import interview.guide.common.evaluation.star.model.StarElements;
import interview.guide.common.evaluation.star.model.StarEvaluation;
import interview.guide.common.evaluation.star.model.StarRuleResult;
import interview.guide.infrastructure.export.PdfExportService;
import interview.guide.infrastructure.mapper.InterviewMapperImpl;
import interview.guide.modules.interview.InterviewController;
import interview.guide.modules.interview.model.InterviewAnswerEntity;
import interview.guide.modules.interview.model.InterviewQuestionDTO;
import interview.guide.modules.interview.model.InterviewReportDTO;
import interview.guide.modules.interview.model.InterviewReportDTO.QuestionEvaluation;
import interview.guide.modules.interview.model.InterviewSessionEntity;
import interview.guide.modules.interview.repository.InterviewAnswerRepository;
import interview.guide.modules.interview.repository.InterviewSessionRepository;
import interview.guide.modules.resume.repository.ResumeRepository;
import interview.guide.modules.resume.service.ResumePersistenceService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import tools.jackson.databind.ObjectMapper;

import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
@DisplayName("文字面试 STAR 报告保存和重载")
class InterviewStarReportTest {
  private static final StarEvaluation STAR = new StarEvaluation(
      new StarElements(null, null, new StarElement("优化", "我优化", 0.9, true, 0, 3),
          null, List.of("situation", "task", "result")),
      List.of(new StarRuleResult("SUBJECTIVITY", "主体性", "subjectivity", 15, 0.8,
          true, "个人贡献", List.of("我优化"))),
      80, 90, 86, 0.4, false, StarEvaluation.Strategy.FUSED, null, "v1", "p1", true);

  @Mock private InterviewSessionRepository sessions;
  @Mock private InterviewAnswerRepository answers;
  @Mock private InterviewSessionService sessionService;
  private final ObjectMapper json = new ObjectMapper();
  private final InterviewSessionEntity session = new InterviewSessionEntity();
  private InterviewPersistenceService persistence;
  private InterviewHistoryService history;
  private InterviewController controller;

  @BeforeEach
  void setUp() {
    persistence = new InterviewPersistenceService(sessions, answers, mock(ResumeRepository.class), json);
    history = new InterviewHistoryService(persistence, mock(PdfExportService.class), json,
        new InterviewMapperImpl());
    controller = new InterviewController(sessionService, history, persistence,
        mock(ResumePersistenceService.class));
    session.setSessionId("sid");
    session.setQuestionsJson(json.writeValueAsString(List.of(
        InterviewQuestionDTO.create(0, "项目难点", "PROJECT", "项目经历"),
        InterviewQuestionDTO.create(1, "项目结果", "PROJECT", "项目经历"))));
    when(sessions.findBySessionId("sid")).thenReturn(Optional.of(session));
  }

  @Test
  @DisplayName("重载报告和历史详情使用同一份证据、规则和版本，未作答题无 STAR，不重新评分")
  void roundTrip() {
    var answered = addAnswer(0, "我优化了接口");
    var skipped = addAnswer(1, null);
    when(answers.findBySession_SessionIdOrderByQuestionIndex("sid")).thenReturn(session.getAnswers());
    var report = report(List.of(
        new QuestionEvaluation(0, "项目难点", "项目经历", "我优化了接口", 86, "反馈", STAR),
        new QuestionEvaluation(1, "项目结果", "项目经历", null, 0, "未答")));

    persistence.saveReport("sid", report);

    verify(answers).saveAll(List.of(answered, skipped));
    assertThat(json.readValue(answered.getStarEvaluationJson(), StarEvaluation.class)).isEqualTo(STAR);
    assertThat(skipped.getStarEvaluationJson()).isNull();
    assertThat(controller.getReport("sid").getData()).isEqualTo(report);
    verifyNoInteractions(sessionService);
    var details = history.getInterviewDetail("sid").answers();
    assertThat(details.getFirst().starEvaluation()).isEqualTo(STAR);
    assertThat(details.getFirst().keyPoints()).containsExactly("指标");
    assertThat(details.getLast().starEvaluation()).isNull();
    session.setQuestionsJson(null);
    assertThat(history.getInterviewDetail("sid").answers().getFirst().starEvaluation())
        .isEqualTo(STAR);
  }

  @Test
  @DisplayName("重评未返回 STAR 或未再包含旧题时清空原结果")
  void clearPreviousResults() {
    var first = addAnswer(0, "我优化了接口");
    var second = addAnswer(1, "降低了延迟");
    first.setStarEvaluationJson(json.writeValueAsString(STAR));
    second.setStarEvaluationJson(json.writeValueAsString(STAR));
    when(answers.findBySession_SessionIdOrderByQuestionIndex("sid")).thenReturn(session.getAnswers());

    persistence.saveReport("sid", report(List.of(
        new QuestionEvaluation(0, "项目难点", "项目经历", "我优化了接口", 86, "反馈"))));

    assertThat(first.getStarEvaluationJson()).isNull();
    assertThat(second.getStarEvaluationJson()).isNull();
    verify(answers).saveAll(List.of(first, second));
  }

  @Test
  @DisplayName("旧记录、损坏的 STAR 字段、未提交题和空白回答均不影响历史详情读取")
  void readLegacyAndInvalidResults() {
    var old = addAnswer(0, "我优化了接口");
    var details = history.getInterviewDetail("sid").answers();
    assertThat(details).hasSize(2).allMatch(answer -> answer.starEvaluation() == null);
    old.setStarEvaluationJson("{broken");
    var blank = addAnswer(1, "  ");
    blank.setStarEvaluationJson(json.writeValueAsString(STAR));
    assertThat(history.getInterviewDetail("sid").answers())
        .allMatch(answer -> answer.starEvaluation() == null);
  }

  @Test
  @DisplayName("会话尚未评估时保留原有生成报告入口")
  void generateIfNecessary() {
    session.setStatus(InterviewSessionEntity.SessionStatus.COMPLETED);
    var generated = report(List.of());
    when(sessionService.generateReport("sid")).thenReturn(generated);
    assertThat(controller.getReport("sid").getData()).isSameAs(generated);
  }

  private InterviewAnswerEntity addAnswer(int index, String text) {
    var answer = new InterviewAnswerEntity();
    answer.setQuestionIndex(index);
    answer.setQuestion(index == 0 ? "项目难点" : "项目结果");
    answer.setCategory("项目经历");
    answer.setUserAnswer(text);
    session.addAnswer(answer);
    return answer;
  }

  private InterviewReportDTO report(List<QuestionEvaluation> details) {
    return new InterviewReportDTO("sid", 2, 43,
        List.of(new InterviewReportDTO.CategoryScore("项目经历", 43, 2)), details,
        "评价", List.of("优势"), List.of("建议"),
        List.of(new InterviewReportDTO.ReferenceAnswer(0, "项目难点", "参考", List.of("指标"))));
  }
}
