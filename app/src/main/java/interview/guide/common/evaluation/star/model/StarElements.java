package interview.guide.common.evaluation.star.model;

import java.util.List;

public record StarElements(
    StarElement situation,
    StarElement task,
    StarElement action,
    StarElement result,
    List<String> missing
) {}
