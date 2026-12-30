package interview.guide.common.evaluation.star.rule;

import java.text.Normalizer;
import java.util.Locale;
import java.util.regex.Pattern;

/** 区分行动中的一般数量与结果中的指标。先屏蔽非绩效数字，避免把人数变化识别为对比。 */
final class StarNumbers {

  private static final String VALUE = "(?<![\\d.])\\d++(?:\\.\\d++)?";
  private static final String UNIT = "(?:%|倍|万|毫秒|秒|ms|qps|tps|gb|mb|元|单|笔|次|条)";
  private static final String CHANGE = "(?:提升|提高|降低|下降|增加|减少|增长|缩短|降|增|升|减)?(?:至|到|→|->)";
  private static final Pattern SPACES = Pattern.compile("\\s+");
  private static final Pattern EXCLUDED = Pattern.compile(
      "(?<!\\d)(?:19|20)\\d{2}(?:[-./]\\d{1,2}(?:[-./]\\d{1,2})?|\\d{4}|(?![\\d.]|" + UNIT + "))"
          + "|" + VALUE + "(?:年|月|日|号|季度)"
          + "|(?:人数|团队规模)(?:为|是|从|由)?" + VALUE + "(?:" + CHANGE + VALUE + ")?"
          + "|(?:" + VALUE + CHANGE + ")?" + VALUE + "(?:十|百|千|万|亿)?(?:多|余)?(?:个)?(?:人|名|位)");
  private static final Pattern NUMBER = Pattern.compile("(?<![a-z])" + VALUE);
  private static final Pattern METRIC = Pattern.compile(
      VALUE + UNIT
          + "|(?:qps|tps|p(?:50|90|95|99|999)|吞吐量|延迟|耗时|响应时间|并发量|订单量|销售额)"
          + "(?:为|是|达|达到|:|=|" + CHANGE + ")?" + VALUE
          + "|(?:从|由)" + VALUE + CHANGE + VALUE);

  private StarNumbers() {}

  static boolean hasNumber(String text) {
    String filtered = filter(text);
    return NUMBER.matcher(filtered).find() || METRIC.matcher(filtered).find();
  }

  static boolean hasMetric(String text) {
    return METRIC.matcher(filter(text)).find();
  }

  private static String filter(String text) {
    String normalized = Normalizer.normalize(text, Normalizer.Form.NFKC).toLowerCase(Locale.ROOT);
    return EXCLUDED.matcher(SPACES.matcher(normalized).replaceAll("")).replaceAll("；");
  }
}
