package interview.guide.common.evaluation.star;

import interview.guide.common.evaluation.star.StarElementsExtraction.Element;
import interview.guide.common.evaluation.star.model.StarElement;
import interview.guide.common.evaluation.star.model.StarElements;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;
import org.springframework.util.Assert;

import java.util.ArrayList;
import java.util.List;

@Component
@RequiredArgsConstructor
public class StarEvidenceValidator {
  private final StarEvaluationProperties properties;

  public StarElements validate(String answer, StarElementsExtraction raw) {
    Assert.notNull(raw, "STAR 提取结果为空");
    // 区分空 JSON 与显式声明四项均缺失的合法结果。
    Assert.isTrue(raw.situation() != null || raw.task() != null || raw.action() != null
        || raw.result() != null || (raw.missing() != null && raw.missing()
        .containsAll(List.of("situation", "task", "action", "result"))), "STAR 输出缺少必要字段");
    int[] offsets = new int[answer.length()];
    String normalized = normalize(answer, offsets);
    List<String> missing = new ArrayList<>();
    return new StarElements(
        locate("situation", raw.situation(), answer, normalized, offsets, missing),
        locate("task", raw.task(), answer, normalized, offsets, missing),
        locate("action", raw.action(), answer, normalized, offsets, missing),
        locate("result", raw.result(), answer, normalized, offsets, missing),
        List.copyOf(missing));
  }

  private StarElement locate(String key, Element element, String answer, String normalized,
                             int[] offsets, List<String> missing) {
    if (element == null || element.summary() == null || element.summary().isBlank()) {
      missing.add(key);
      return null;
    }
    String summary = element.summary().strip();
    Double value = element.confidence();
    double confidence = value == null || !Double.isFinite(value) ? 0 : Math.clamp(value, 0, 1);
    String quote = element.evidence() == null ? "" : normalize(element.evidence(), null);
    int match = quote.isEmpty() ? -1 : normalized.indexOf(quote);
    if (match < 0) {
      return new StarElement(summary, null,
          Math.min(confidence, properties.invalidEvidenceConfidenceCap()), false, null, null);
    }
    int start = offsets[match];
    int end = offsets[match + quote.length() - 1] + 1;
    return new StarElement(summary, answer.substring(start, end), confidence, true, start, end);
  }

  private static String normalize(String text, int[] offsets) {
    StringBuilder result = new StringBuilder(text.length());
    for (int i = 0; i < text.length(); i++) {
      char c = text.charAt(i);
      if (Character.isWhitespace(c) || Character.isSpaceChar(c)) {
        continue;
      }
      if (offsets != null) {
        offsets[result.length()] = i;
      }
      result.append(switch (c) {
        case '“', '”', '＂' -> '"';
        case '‘', '’', '＇' -> '\'';
        case '。' -> '.';
        case '，' -> ',';
        case '：' -> ':';
        case '；' -> ';';
        case '（' -> '(';
        case '）' -> ')';
        case '！' -> '!';
        case '？' -> '?';
        case '％' -> '%';
        default -> Character.toLowerCase(c);
      });
    }
    return result.toString();
  }
}
