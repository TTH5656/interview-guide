package interview.guide.common.evaluation.star.rule;

import interview.guide.common.evaluation.star.model.StarElement;
import interview.guide.common.evaluation.star.model.StarElements;

import java.text.Normalizer;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.regex.Pattern;

/** 只使用上游已定位的引文；摘要和原回答中的其他数字不能补足证据。 */
record StarRuleContext(String question, String answer, StarElements elements, double lowConfidence) {

  private static final Pattern NON_TEXT = Pattern.compile("[^\\p{L}\\p{N}]+");
  private static final Pattern TIME = Pattern.compile(
      "(?<!\\d)\\d++\\s*(?:年|月|日|天|周|季度|小时|分钟)|大促|期间|当时|上线前|上线后|高峰");
  private static final Pattern ACTION = Pattern.compile(
      "设计|实现|开发|搭建|重构|引入|优化|拆分|迁移|解决|排查|定位|改造|部署|推动|协调|落地|分析");
  private static final Pattern OBJECT = Pattern.compile(
      "接口|系统|服务|模块|平台|链路|数据|缓存|索引|队列|订单|用户|业务|流程|方案|算法|模型|产品|客户");
  private static final Pattern STRONG = Pattern.compile(
      "(?:我(?!们)|本人)(?:独立|亲自|主要|主动)?(?:负责|主导|牵头|承担|" + ACTION + ")");
  private static final Pattern WEAK = Pattern.compile("(?:我|本人)(?:参与|配合|协助|支持|跟进)");
  private static final Pattern TEAM = Pattern.compile("我们|团队|小组|大家");
  private static final Pattern CAUSE = Pattern.compile("因此|从而|所以|由此|使得|得益于|促使|带来|导致");

  Match completeness() {
    double s = credit(elements.situation());
    double t = credit(elements.task());
    double a = credit(elements.action());
    double r = credit(elements.result());
    String explanation = "要素得分 S=%s，T=%s，A=%s，R=%s（缺失 0，低置信或引文无效 0.5）"
        .formatted(s, t, a, r);
    return new Match((s + t + a + r) / 4, explanation, List.of());
  }

  private double credit(StarElement element) {
    if (element == null) {
      return 0;
    }
    return !valid(element) || element.confidence() < lowConfidence ? 0.5 : 1;
  }

  Match specificity() {
    List<String> quotes = details().values().stream().map(StarElement::evidence).toList();
    if (quotes.isEmpty()) {
      return new Match(0, "缺少有效细节引文", quotes);
    }
    String text = String.join("；", quotes);
    long length = compact(text).codePoints().count();
    var hits = new ArrayList<String>();
    if (TIME.matcher(text).find()) hits.add("时间");
    if (StarNumbers.hasNumber(text)) hits.add("数字");
    if (ACTION.matcher(text).find()) hits.add("动作");
    if (OBJECT.matcher(text).find()) hits.add("对象");
    double score = 0.35 * Math.min(1, length / 80.0) + 0.65 * hits.size() / 4;
    String features = hits.isEmpty() ? "无" : String.join("、", hits);
    return new Match(score, "去重后有效字符 %d，细节命中：%s".formatted(length, features), quotes);
  }

  Match subjectivity() {
    List<String> quotes = details().entrySet().stream()
        .filter(entry -> entry.getKey() == 'A' || entry.getKey() == 'R')
        .map(entry -> entry.getValue().evidence()).toList();
    String text = String.join("；", quotes);
    long strong = STRONG.matcher(text).results().count();
    long weak = WEAK.matcher(text).results().count();
    long team = TEAM.matcher(text).results().count();
    double self = strong + 0.5 * weak;
    double score = Math.min(1, 2 * self / (self + team + 1));
    String explanation = quotes.isEmpty() ? "缺少有效行动或结果引文"
        : "个人贡献词 %d，参与词 %d，团队词 %d".formatted(strong, weak, team);
    return new Match(score, explanation, quotes);
  }

  Match quantification() {
    Map<Character, StarElement> details = details();
    StarElement result = details.get('R');
    if (result != null && StarNumbers.hasMetric(result.evidence())) {
      return new Match(1, "结果包含指标数值或前后对比", List.of(result.evidence()));
    }
    StarElement action = details.get('A');
    if (action != null && StarNumbers.hasNumber(action.evidence())) {
      return new Match(0.5, "仅行动包含有效数字", List.of(action.evidence()));
    }
    return new Match(0, "未找到有效量化证据（排除日期、人数等）", List.of());
  }

  Match logic() {
    List<StarElement> details = List.copyOf(details().values());
    if (details.size() != 4 || details.stream().anyMatch(e -> e.evidenceStart() == null)) {
      return Match.notApplicable("需要四项不同且可定位的有效细节引文");
    }
    int ordered = 0;
    for (int i = 1; i < details.size(); i++) {
      if (details.get(i - 1).evidenceStart() < details.get(i).evidenceStart()) {
        ordered++;
      }
    }
    String result = elements.result().evidence();
    boolean cause = CAUSE.matcher(result).find();
    Set<String> common = grams(compact(elements.action().evidence()));
    common.retainAll(grams(compact(result)));
    double score = 0.5 * ordered / 3 + (cause ? 0.25 : 0) + (common.isEmpty() ? 0 : 0.25);
    String explanation = "相邻要素顺序正确 %d/3，%s因果词，行动与结果%s词汇重叠"
        .formatted(ordered, cause ? "有" : "无", common.isEmpty() ? "无" : "有");
    return new Match(score, explanation, details.stream().map(StarElement::evidence).toList());
  }

  Match relevance() {
    String prompt = compact(question);
    if (prompt.isEmpty()) {
      return Match.notApplicable("问题没有可匹配的字符");
    }
    String reply = compact(answer);
    Set<String> terms = grams(prompt);
    int total = terms.size();
    if (prompt.codePointCount(0, prompt.length()) == 1) {
      terms.removeIf(term -> !reply.contains(term));
    } else {
      terms.retainAll(grams(reply));
    }
    return new Match((double) terms.size() / total,
        "回答覆盖问题字面片段 %d/%d".formatted(terms.size(), total), List.of());
  }

  /** 同一引文按 S/T/A/R 首次出现的角色计分，防止行动重复充当量化结果。 */
  private Map<Character, StarElement> details() {
    String prompt = compact(question);
    Set<String> seen = new HashSet<>();
    var details = new LinkedHashMap<Character, StarElement>();
    details.put('S', elements.situation());
    details.put('T', elements.task());
    details.put('A', elements.action());
    details.put('R', elements.result());
    details.values().removeIf(element -> {
      if (!valid(element)) return true;
      String key = compact(element.evidence());
      return key.codePointCount(0, key.length()) < 4 || prompt.contains(key) || !seen.add(key);
    });
    return details;
  }

  private static boolean valid(StarElement element) {
    return element != null && element.evidenceValid()
        && element.evidence() != null && !element.evidence().isBlank();
  }

  private static String compact(String text) {
    if (text == null) return "";
    String normalized = Normalizer.normalize(text, Normalizer.Form.NFKC).toLowerCase(Locale.ROOT);
    return NON_TEXT.matcher(normalized).replaceAll("");
  }

  private static Set<String> grams(String text) {
    int[] points = text.codePoints().toArray();
    Set<String> terms = new HashSet<>();
    if (points.length == 1) terms.add(text);
    for (int i = 1; i < points.length; i++) {
      terms.add(new String(points, i - 1, 2));
    }
    return terms;
  }

  record Match(double satisfaction, boolean applicable, String explanation, List<String> quotes) {
    Match(double satisfaction, String explanation, List<String> quotes) {
      this(satisfaction, true, explanation, quotes);
    }

    static Match notApplicable(String explanation) {
      return new Match(0, false, explanation, List.of());
    }
  }
}
