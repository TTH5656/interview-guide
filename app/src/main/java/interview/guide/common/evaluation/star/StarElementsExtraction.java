package interview.guide.common.evaluation.star;

import java.util.List;

/** 只用于模型输出；缺失项、引文位置和有效性最终由服务端确定。 */
public record StarElementsExtraction(
    Element situation,
    Element task,
    Element action,
    Element result,
    List<String> missing
) {
  public record Element(String summary, String evidence, Double confidence) {}
}
