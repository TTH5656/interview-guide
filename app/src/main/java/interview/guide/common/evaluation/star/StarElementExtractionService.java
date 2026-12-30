package interview.guide.common.evaluation.star;

import interview.guide.common.ai.StructuredOutputInvoker;
import interview.guide.common.evaluation.QaRecord;
import interview.guide.common.exception.ErrorCode;
import lombok.extern.slf4j.Slf4j;
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.prompt.PromptTemplate;
import org.springframework.ai.converter.BeanOutputConverter;
import org.springframework.stereotype.Service;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;

@Slf4j
@Service
public class StarElementExtractionService {
  private final StructuredOutputInvoker invoker;
  private final ObjectMapper mapper;
  private final BeanOutputConverter<StarElementsExtraction> converter =
      new BeanOutputConverter<>(StarElementsExtraction.class);
  private final String system;
  private final PromptTemplate user;

  public StarElementExtractionService(StructuredOutputInvoker invoker, ObjectMapper mapper,
                                      StarEvaluationProperties properties) throws IOException {
    this.invoker = invoker;
    this.mapper = mapper;
    this.system = properties.extractionSystemPrompt().getContentAsString(StandardCharsets.UTF_8)
        + "\n\n" + converter.getFormat();
    this.user = new PromptTemplate(properties.extractionUserPrompt());
  }

  StarElementsExtraction extract(ChatClient client, QaRecord qa, String answer,
                                 QaRecord parent, String baseline) {
    Map<String, String> data = new LinkedHashMap<>();
    data.put("question", prefix(qa.question(), 2000));
    data.put("category", qa.category());
    data.put("type", qa.type());
    data.put("answer", answer);
    if (parent != null) {
      data.put("parentQuestion", prefix(parent.question(), 1000));
      data.put("parentAnswer", prefix(parent.userAnswer(), 2000));
    }
    var ref = qa.starReference();
    if (ref != null) {
      data.put("referenceAnswer", prefix(ref.referenceAnswer(), 1500));
      data.put("scoringRubric", prefix(ref.scoringRubric(), 1000));
      if (ref.keyPoints() != null) {
        data.put("keyPoints", prefix(String.join("；", ref.keyPoints()), 1000));
      }
    } else {
      data.put("baseline", baseline == null || baseline.isBlank()
          ? "无参考评分依据" : prefix(baseline, 2000));
    }
    String prompt = user.render(Map.of("data", mapper.writeValueAsString(data)));
    return invoker.invoke(client, system, prompt, converter, ErrorCode.INTERVIEW_EVALUATION_FAILED,
        "STAR 要素提取失败：", "STAR 要素提取", log);
  }

  static String prefix(String text, int limit) {
    if (text == null || text.length() <= limit) {
      return text;
    }
    int end = Character.isHighSurrogate(text.charAt(limit - 1)) ? limit - 1 : limit;
    return text.substring(0, end);
  }
}
