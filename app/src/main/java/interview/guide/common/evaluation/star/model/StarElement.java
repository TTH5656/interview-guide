package interview.guide.common.evaluation.star.model;

/** 证据必须是原回答的 UTF-16 [start, end) 切片；无法定位时三个引文字段均为空。 */
public record StarElement(
    String summary,
    String evidence,
    double confidence,
    boolean evidenceValid,
    Integer evidenceStart,
    Integer evidenceEnd
) {}
