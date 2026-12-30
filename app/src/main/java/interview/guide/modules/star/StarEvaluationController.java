package interview.guide.modules.star;

import interview.guide.common.annotation.RateLimit;
import interview.guide.common.evaluation.star.model.StarEvaluation;
import interview.guide.common.result.Result;
import io.swagger.v3.oas.annotations.Operation;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequiredArgsConstructor
@RequestMapping("/api/star")
public class StarEvaluationController {
  private final StarSampleService service;

  @Operation(summary = "独立评测一条 STAR 样本，不写入面试记录")
  @PostMapping("/evaluate")
  @RateLimit(dimension = RateLimit.Dimension.GLOBAL, count = 60, timeUnit = RateLimit.TimeUnit.MINUTES)
  @RateLimit(dimension = RateLimit.Dimension.IP, count = 20, timeUnit = RateLimit.TimeUnit.MINUTES)
  public Result<StarEvaluation> evaluate(@Valid @RequestBody StarEvaluateRequest request) {
    return Result.success(service.evaluate(request));
  }
}
