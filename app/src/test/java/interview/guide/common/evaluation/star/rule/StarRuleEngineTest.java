package interview.guide.common.evaluation.star.rule;

import interview.guide.common.evaluation.star.StarEvaluationProperties;
import interview.guide.common.evaluation.star.StarEvaluationProperties.Rule;
import interview.guide.common.evaluation.star.model.StarElement;
import interview.guide.common.evaluation.star.model.StarElements;
import interview.guide.common.evaluation.star.model.StarRuleResult;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

import java.util.List;
import java.util.Set;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatIllegalArgumentException;
import static org.assertj.core.api.Assertions.within;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

@DisplayName("STAR 确定性规则引擎")
class StarRuleEngineTest {

  private static final StarElements EMPTY = new StarElements(null, null, null, null,
      List.of("situation", "task", "action", "result"));

  private static StarRuleEngine engine(Rule... rules) {
    return new StarRuleEngine(new StarEvaluationProperties(
        true, 0.4, 20, 0.5, 0.3, 8000, Set.of(), Set.of(), "v1", "v1", null, null, List.of(rules)));
  }

  private static StarElement quote(String text, int start) {
    return new StarElement(text, text, 0.9, true, start, start + text.length());
  }

  private static StarElements actionResult(String action, String result) {
    return new StarElements(null, null,
        action == null ? null : quote(action, 0),
        result == null ? null : quote(result, action == null ? 0 : action.length()), List.of());
  }

  private static StarRuleResult evaluate(String code, StarElements elements) {
    return engine(new Rule(code, 1, true)).evaluate("", "", elements).rules().getFirst();
  }

  @Nested
  @DisplayName("完整性与细节证据")
  class Evidence {

    @Test
    @DisplayName("低置信和引文无效各得半分，等于阈值得满分，缺失不得分")
    void partialCredit() {
      var elements = new StarElements(
          new StarElement("情境", "大促期间", 0.49, true, 0, 4),
          new StarElement("任务", "治理订单", 0.5, true, 4, 8),
          null, new StarElement("提升了50%", null, 0.9, false, null, null), List.of("action"));
      assertThat(evaluate("COMPLETENESS", elements).satisfaction()).isEqualTo(0.5);
      assertThat(evaluate("QUANTIFICATION", elements).satisfaction()).isZero();
      assertThat(evaluate("SPECIFICITY", elements).evidenceQuotes()).containsExactly("大促期间", "治理订单");
    }

    @Test
    @DisplayName("四项缺失仍有合法零分，逻辑性不参与")
    void allMissing() {
      var rules = engine(new Rule("COMPLETENESS", 30, true), new Rule("SPECIFICITY", 20, true),
          new Rule("SUBJECTIVITY", 15, true), new Rule("QUANTIFICATION", 20, true),
          new Rule("LOGIC", 15, true));
      var result = rules.evaluate("", "", EMPTY);
      assertThat(result.score()).isZero();
      assertThat(result.rules()).extracting(StarRuleResult::applicable)
          .containsExactly(true, true, true, true, false);
    }

    @Test
    @DisplayName("重复引文忽略大小写、空白、标点，仅按首次角色计分")
    void deduplicate() {
      String action = "我参与优化接口，延迟降至80ms";
      var single = actionResult(action, null);
      var both = actionResult(action, "我参与优化接口，延迟降至 80 MS。");
      for (String code : List.of("SPECIFICITY", "SUBJECTIVITY", "QUANTIFICATION")) {
        assertThat(evaluate(code, both)).isEqualTo(evaluate(code, single));
      }
      assertThat(evaluate("QUANTIFICATION", both).satisfaction()).isEqualTo(0.5);
      StarElement shared = quote(action, 0);
      StarElements repeated = new StarElements(shared, shared, shared, shared, List.of());
      assertThat(evaluate("SUBJECTIVITY", repeated).satisfaction()).isZero();
      assertThat(evaluate("QUANTIFICATION", repeated).satisfaction()).isZero();
      assertThat(evaluate("LOGIC", repeated).applicable()).isFalse();
    }

    @Test
    @DisplayName("过短和复述题目的有效原文不提供细节分")
    void echoAndShortQuotes() {
      String question = "请说说，我负责的接口如何降低 30% 延迟？";
      var elements = actionResult("我负责的接口如何降低30％延迟", "99%");
      var rules = engine(new Rule("SPECIFICITY", 1, true), new Rule("SUBJECTIVITY", 1, true),
          new Rule("QUANTIFICATION", 1, true));
      var result = rules.evaluate(question, "我负责的接口如何降低30％延迟，99%", elements);
      assertThat(result.rules()).allSatisfy(rule -> {
        assertThat(rule.applicable()).isTrue();
        assertThat(rule.satisfaction()).isZero();
        assertThat(rule.evidenceQuotes()).isEmpty();
      });
    }

    @Test
    @DisplayName("具体性按截断长度和四类细节计分，每类只计一次")
    void lengthAndFeatures() {
      String quote = "大促期间我优化订单接口并拆分3条链路";
      var result = evaluate("SPECIFICITY", actionResult(quote, null));
      assertThat(result.satisfaction()).isCloseTo(0.35 * quote.length() / 80 + 0.65, within(1e-9));
      assertThat(result.explanation()).contains("时间、数字、动作、对象");
      assertThat(evaluate("SPECIFICITY", actionResult(quote.repeat(6), null)).satisfaction())
          .isEqualTo(1);
      assertThat(evaluate("SPECIFICITY", actionResult("情况比较复杂", null)).satisfaction())
          .isCloseTo(0.35 * 6 / 80, within(1e-9));
    }

    @Test
    @DisplayName("主体性区分主导、参与和团队词，低置信不扣细节分")
    void ownership() {
      var action = new StarElement("行动", "我主导了重构", 0.1, true, 0, 6);
      var elements = new StarElements(null, null, action, null, List.of());
      assertThat(evaluate("SUBJECTIVITY", elements).satisfaction()).isEqualTo(1);
      assertThat(evaluate("SUBJECTIVITY", actionResult("我参与了重构", "团队顺利上线")).satisfaction())
          .isCloseTo(0.4, within(1e-9));
      assertThat(evaluate("SUBJECTIVITY", actionResult("我们负责接口", null)).satisfaction()).isZero();
    }
  }

  @Nested
  @DisplayName("量化性")
  class Quantification {

    @ParameterizedTest
    @ValueSource(strings = {"大促期间提升了 30.5％", "吞吐量从800提升到3000", "接口P99降至80ms",
        "达到3000 QPS", "QPS：3000", "累计订单超过2万", "处理效率提高3倍", "值由9到15",
        "2025年项目组5人，响应时间从200毫秒降至80毫秒"})
    @DisplayName("结果指标或对比得满分，优先于行动数字")
    void metric(String result) {
      var scored = evaluate("QUANTIFICATION", actionResult("我拆分了3个服务", result));
      assertThat(scored.satisfaction()).isEqualTo(1);
      assertThat(scored.evidenceQuotes()).containsExactly(result);
    }

    @ParameterizedTest
    @ValueSource(strings = {"性能提升明显", "已在2025年12月3日上线", "在2025-01-01发布",
        "在2025/3/4交付", "已于2025完成", "周期从2023年到2025年", "团队从5人增加到10人",
        "团队人数从3增加到8", "我带领10名工程师", "共计3万人参与", "共5个人", "P99表现改善"})
    @DisplayName("定性描述、日历、人数与无读数的指标名在行动和结果均不得分")
    void irrelevantNumbers(String text) {
      assertThat(evaluate("QUANTIFICATION", actionResult(null, text)).satisfaction()).isZero();
      assertThat(evaluate("QUANTIFICATION", actionResult(text, null)).satisfaction()).isZero();
    }

    @Test
    @DisplayName("普通数量只在行动中得半分，结果裸数字和未引用原文不替代指标")
    void fallback() {
      String action = "我拆分了3个服务";
      var result = evaluate("QUANTIFICATION", actionResult(action, "提升明显"));
      assertThat(result.satisfaction()).isEqualTo(0.5);
      assertThat(result.evidenceQuotes()).containsExactly(action);
      assertThat(engine(new Rule("QUANTIFICATION", 1, true))
          .evaluate("", "上线版本3，延迟下降50%", actionResult(null, "上线版本3")).score()).isZero();
    }
  }

  @Nested
  @DisplayName("逻辑性、相关性与汇总")
  class Scoring {

    @Test
    @DisplayName("逻辑性独立检查相邻顺序、因果词及行动与结果重叠")
    void logicFeatures() {
      StarElement s = quote("大促订单积压", 0);
      StarElement t = quote("需要减少超时", 10);
      StarElement a = quote("我引入订单缓存", 20);
      StarElement r = quote("因此订单处理加快", 30);
      assertThat(logic(s, t, a, r)).isEqualTo(1);
      assertThat(logic(t, s, a, r)).isCloseTo(0.5 + 1.0 / 3, within(1e-9));
      assertThat(logic(s, t, a, quote("订单处理加快", 30))).isEqualTo(0.75);
      assertThat(logic(s, t, a, quote("因此吞吐提升", 30))).isEqualTo(0.75);
      assertThat(logic(s, t, a, quote("吞吐提升", 30))).isEqualTo(0.5);
    }

    private double logic(StarElement s, StarElement t, StarElement a, StarElement r) {
      return evaluate("LOGIC", new StarElements(s, t, a, r, List.of())).satisfaction();
    }

    @Test
    @DisplayName("相关性按去重字面双字符覆盖，单字问题退化为单字匹配")
    void relevance() {
      var engine = engine(new Rule("RELEVANCE", 1, true));
      assertThat(engine.evaluate("订单缓存", "我负责订单", EMPTY).score()).isEqualTo(33);
      assertThat(engine.evaluate("QPS？", "提高 qps", EMPTY).score()).isEqualTo(100);
      assertThat(engine.evaluate("好", "很好", EMPTY).score()).isEqualTo(100);
      assertThat(engine.evaluate("好", "一般", EMPTY).score()).isZero();
    }

    @Test
    @DisplayName("按配置顺序保留启用规则，排除不适用权重并仅在汇总后四舍五入")
    void weightedScore() {
      var engine = engine(new Rule("RELEVANCE", 1, true), new Rule("UNKNOWN", 5, false),
          new Rule("LOGIC", 15, true), new Rule("COMPLETENESS", 7, true));
      var result = engine.evaluate("缓存", "缓存", EMPTY);
      assertThat(result.rules()).extracting(StarRuleResult::code)
          .containsExactly("RELEVANCE", "LOGIC", "COMPLETENESS");
      assertThat(result.score()).isEqualTo(13);
      assertThat(result).isEqualTo(engine.evaluate("缓存", "缓存", EMPTY));
    }

    @Test
    @DisplayName("全部不适用或全部停用时规则分不可用")
    void noApplicableRules() {
      var engine = engine(new Rule("RELEVANCE", 1, true), new Rule("LOGIC", 1, true));
      var result = engine.evaluate(" ", "", EMPTY);
      assertThat(result.score()).isNull();
      assertThat(result.rules()).hasSize(2).noneMatch(StarRuleResult::applicable);
      assertThat(engine(new Rule("COMPLETENESS", 1, false)).evaluate("", "", EMPTY).score())
          .isNull();
    }

    @Test
    @DisplayName("未知启用规则在构造时失败")
    void unknownRule() {
      assertThatIllegalArgumentException().isThrownBy(() -> engine(new Rule("UNKNOWN", 1, true)))
          .withMessageContaining("UNKNOWN");
    }

    @Test
    @DisplayName("异常规则保留解释且不参与权重，不向外暴露异常原文")
    void isolateFailure() {
      StarElement broken = mock(StarElement.class);
      when(broken.evidenceValid()).thenReturn(true);
      when(broken.evidence()).thenReturn("我负责治理接口");
      when(broken.confidence()).thenThrow(new IllegalStateException("原文"));
      var elements = new StarElements(null, null, broken, null, List.of());
      var engine = engine(new Rule("COMPLETENESS", 30, true), new Rule("SUBJECTIVITY", 15, true));
      var result = engine.evaluate("", "", elements);
      assertThat(result.rules().getFirst().applicable()).isFalse();
      assertThat(result.rules().getFirst().explanation()).contains("异常").doesNotContain("原文");
      assertThat(result.score()).isEqualTo(100);
    }
  }
}
