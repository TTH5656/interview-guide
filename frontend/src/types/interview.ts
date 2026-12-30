// 面试相关类型定义

import type { CategoryDTO } from '../api/skill';

export interface InterviewSession {
  sessionId: string;
  resumeText: string;
  totalQuestions: number;
  currentQuestionIndex: number;
  questions: InterviewQuestion[];
  status: 'CREATED' | 'IN_PROGRESS' | 'COMPLETED' | 'EVALUATED';
  knowledgeBaseId?: number | null;
  interviewCategory?: string | null;
}

export interface InterviewQuestion {
  questionIndex: number;
  question: string;
  type: string;
  category: string;
  topicSummary?: string | null;
  userAnswer: string | null;
  score: number | null;
  feedback: string | null;
  isFollowUp?: boolean;
  parentQuestionIndex?: number | null;
  referenceAnswer?: string | null;
  keyPoints?: string[];
  scoringRubric?: string | null;
  sourceContext?: string | null;
}

export interface CreateInterviewRequest {
  resumeText: string;
  questionCount: number;
  resumeId?: number;
  forceCreate?: boolean;
  llmProvider?: string;
  skillId: string;
  difficulty?: string;
  customCategories?: CategoryDTO[];
  jdText?: string;
  requestId?: string;
}

export interface SubmitAnswerRequest {
  sessionId: string;
  questionIndex: number;
  answer: string;
}

export interface SubmitAnswerResponse {
  hasNextQuestion: boolean;
  nextQuestion: InterviewQuestion | null;
  currentIndex: number;
  totalQuestions: number;
}

export interface CurrentQuestionResponse {
  completed: boolean;
  question?: InterviewQuestion;
  message?: string;
}

export interface InterviewReport {
  sessionId: string;
  totalQuestions: number;
  overallScore: number;
  categoryScores: CategoryScore[];
  questionDetails: QuestionEvaluation[];
  overallFeedback: string;
  strengths: string[];
  improvements: string[];
  referenceAnswers: ReferenceAnswer[];
}

export interface CategoryScore {
  category: string;
  score: number;
  questionCount: number;
}

export interface QuestionEvaluation {
  questionIndex: number;
  question: string;
  category: string;
  userAnswer: string;
  score: number;
  feedback: string;
  star?: StarEvaluation | null;
}

export type StarElementKey = 'situation' | 'task' | 'action' | 'result';

export interface StarElement {
  summary: string;
  evidence: string | null;
  confidence: number;
  evidenceValid: boolean;
  evidenceStart: number | null;
  evidenceEnd: number | null;
}

export interface StarElements extends Record<StarElementKey, StarElement | null> {
  missing: StarElementKey[];
}

export interface StarRuleResult {
  code: string;
  label: string;
  dimension: string;
  weight: number;
  satisfaction: number;
  applicable: boolean;
  explanation: string;
  evidenceQuotes: string[];
}

export interface StarEvaluation {
  elements: StarElements | null;
  rules: StarRuleResult[];
  ruleScore: number | null;
  llmScore: number | null;
  finalScore: number;
  alpha: number;
  conflict: boolean;
  strategy: 'FUSED' | 'LLM_ONLY' | 'RULE_ONLY' | 'DEGRADED';
  degradeReason: 'EXTRACTION_FAILED' | 'LLM_UNAVAILABLE' | 'BOTH_FAILED'
    | 'NO_APPLICABLE_RULES' | 'LLM_SCORE_NOT_PROVIDED' | 'RULE_FAILED' | null;
  ruleVersion: string;
  promptVersion: string;
  answerTruncated: boolean;
}

export interface ReferenceAnswer {
  questionIndex: number;
  question: string;
  referenceAnswer: string;
  keyPoints: string[];
}
