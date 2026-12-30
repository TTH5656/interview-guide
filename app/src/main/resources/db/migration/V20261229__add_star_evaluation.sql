-- 旧记录以及未执行 STAR 评测的回答保留 NULL。
ALTER TABLE interview_answers
  ADD COLUMN IF NOT EXISTS star_evaluation_json TEXT;
