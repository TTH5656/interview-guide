package interview.guide.common.evaluation.star;

import interview.guide.common.evaluation.QaRecord;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;

import java.util.Locale;
import java.util.regex.Pattern;

@Component
@RequiredArgsConstructor
public class StarEligibilityResolver {
  private static final Pattern FOLLOW_UP = Pattern.compile("[（(]\\s*追问\\s*\\d*\\s*[）)]$");
  private final StarEvaluationProperties properties;

  boolean eligible(QaRecord qa, QaRecord parent) {
    if (!properties.enabled() || qa.userAnswer() == null || qa.userAnswer().isBlank()) {
      return false;
    }
    QaRecord source = parent == null ? qa : parent;
    // 有明确技能类型时优先信任类型，避免技术题因展示标签碰巧相同而被打结构分。
    if (source.type() != null && !source.type().isBlank()) {
      return properties.eligibleTypes().contains(source.type().strip().toUpperCase(Locale.ROOT));
    }
    return source.category() != null && properties.eligibleCategories().contains(
        FOLLOW_UP.matcher(source.category().strip()).replaceFirst("").strip());
  }
}
