import { Fragment } from 'react';
import { AlertTriangle, ChevronDown, Info, ListChecks } from 'lucide-react';
import type { StarElement, StarElementKey, StarElements, StarEvaluation } from '../types/interview';
import { getEvidenceRange, getHighlightRanges, getStarElement, STAR_KEYS } from '../utils/starEvidence';

const elementLabels = { situation: '情境', task: '任务', action: '行动', result: '结果' };
const strategyLabels = {
  FUSED: '融合评分',
  LLM_ONLY: '仅 LLM 评分',
  RULE_ONLY: '仅规则评分',
  DEGRADED: '降级评分',
};
const reasons: Record<NonNullable<StarEvaluation['degradeReason']>, string> = {
  EXTRACTION_FAILED: 'STAR 要素提取失败',
  LLM_UNAVAILABLE: 'LLM 语义评分不可用',
  BOTH_FAILED: '规则分与 LLM 分均不可用，最终分不代表实际表现',
  NO_APPLICABLE_RULES: '本题没有适用的评分规则',
  LLM_SCORE_NOT_PROVIDED: '未提供 LLM 语义分',
  RULE_FAILED: 'STAR 规则计算失败',
};

export function StarAnswerText({ answer, elements }: { answer: string; elements?: StarElements | null }) {
  if (!elements) return answer;
  const ranges = getHighlightRanges(elements, answer);
  if (!ranges.length) return answer;

  return (
    <>
      {ranges.map(({ start, end }, index) => (
        <Fragment key={start}>
          {answer.slice(index ? ranges[index - 1].end : 0, start)}
          <mark title="STAR 原文证据" className="rounded-sm bg-primary-100 text-inherit underline decoration-primary-400 underline-offset-4 dark:bg-primary-800/60">
            {answer.slice(start, end)}
          </mark>
        </Fragment>
      ))}
      {answer.slice(ranges[ranges.length - 1].end)}
    </>
  );
}

function Evidence({ element, answer }: { element: StarElement; answer: string }) {
  const range = getEvidenceRange(element, answer);
  if (!range) {
    return (
      <p className="flex items-start gap-1 text-xs text-amber-700 dark:text-amber-300">
        <AlertTriangle aria-hidden className="size-3.5 shrink-0" />
        无法在回答中定位该证据
      </p>
    );
  }

  const quote = answer.slice(range.start, range.end);
  const content = (
    <blockquote className="whitespace-pre-wrap border-l-2 border-primary-200 pl-2 text-xs leading-5 text-slate-600 dark:border-primary-700 dark:text-slate-300">
      “{quote}”
    </blockquote>
  );
  if (quote.length <= 80 && !quote.includes('\n')) return content;
  return (
    <details className="space-y-1">
      <summary className="cursor-pointer text-xs text-primary-700 dark:text-primary-300">原文证据</summary>
      {content}
    </details>
  );
}

function ElementItem({ name, element, answer }: {
  name: StarElementKey;
  element: StarElement | null;
  answer: string;
}) {
  return (
    <li className="min-w-0 space-y-2 rounded-lg bg-slate-50 p-3 dark:bg-slate-700/50">
      <div className="flex flex-wrap items-center justify-between gap-1">
        <span className="flex items-center gap-1.5 font-medium">
          <span className="grid size-5 place-items-center rounded bg-primary-100 text-xs font-bold text-primary-700 dark:bg-primary-900 dark:text-primary-200">
            {name[0].toUpperCase()}
          </span>
          {elementLabels[name]}
        </span>
        {element ? (
          <span className="text-xs text-slate-500 dark:text-slate-300">
            置信度（模型自评）{Math.round(element.confidence * 100)}%
          </span>
        ) : (
          <span className="rounded bg-red-100 px-1.5 py-0.5 text-xs font-medium text-red-700 dark:bg-red-900/40 dark:text-red-300">
            缺少 {name[0].toUpperCase() + name.slice(1)}
          </span>
        )}
      </div>
      {element && (
        <>
          <p>{element.summary}</p>
          <Evidence element={element} answer={answer} />
        </>
      )}
    </li>
  );
}

export default function StarEvaluationCard({ evaluation, answer }: { evaluation: StarEvaluation; answer: string }) {
  const { elements, rules, strategy, degradeReason, ruleScore, llmScore, finalScore } = evaluation;
  const notices = [
    evaluation.conflict && '规则分与 LLM 分差距较大，已保留双方原因',
    degradeReason && reasons[degradeReason],
    evaluation.answerTruncated && '回答较长，STAR 评测未包含末尾被截断的内容',
  ].filter((notice): notice is string => typeof notice === 'string');

  return (
    <details open className="@container group/star rounded-xl border border-primary-100 text-sm text-slate-800 [overflow-wrap:anywhere] dark:border-slate-600 dark:text-slate-100">
      <summary className="flex cursor-pointer list-none flex-wrap items-center gap-x-2 gap-y-1 rounded-xl bg-primary-50/70 p-3 dark:bg-primary-950/40 [&::-webkit-details-marker]:hidden">
        <ListChecks aria-hidden className="size-4 text-primary-600 dark:text-primary-300" />
        <span className="font-semibold">STAR 评测</span>
        <span className="rounded-full bg-primary-100 px-2 py-0.5 text-xs text-primary-700 dark:bg-primary-900 dark:text-primary-200">
          {strategyLabels[strategy]}
        </span>
        {notices.length > 0 && <Info aria-label="有评测提示" className="size-4 text-amber-600 dark:text-amber-300" />}
        <ChevronDown aria-hidden className="ml-auto size-4 text-slate-500 transition-transform group-open/star:rotate-180 dark:text-slate-300" />
      </summary>
      <div className="space-y-3 p-3">
        <dl className="grid grid-cols-3 divide-x divide-slate-200 text-center text-xs text-slate-600 dark:divide-slate-600 dark:text-slate-300">
          <div><dt>规则分</dt><dd className="text-lg font-semibold">{ruleScore ?? '—'}</dd></div>
          <div><dt>LLM 分</dt><dd className="text-lg font-semibold">{llmScore ?? '—'}</dd></div>
          <div className="text-primary-700 dark:text-primary-300"><dt>最终分</dt><dd className="text-lg font-bold">{finalScore}</dd></div>
        </dl>
        {notices.length > 0 && (
          <div className="space-y-1 rounded-lg bg-amber-50 p-2.5 text-xs leading-5 text-amber-800 dark:bg-amber-900/30 dark:text-amber-200">
            {notices.map(notice => <p key={notice}>{notice}</p>)}
          </div>
        )}
        {elements && (
          <ol className="grid gap-2 @xl:grid-cols-2">
            {STAR_KEYS.map(key => (
              <ElementItem key={key} name={key} element={getStarElement(elements, key)} answer={answer} />
            ))}
          </ol>
        )}
        {rules.length > 0 && (
          <section>
            <h5 className="font-medium">规则命中</h5>
            <ul className="divide-y divide-slate-100 dark:divide-slate-700">
              {rules.map(rule => (
                <li key={rule.code} className={`grid grid-cols-[1fr_auto] items-baseline gap-x-3 gap-y-1 py-2 @xl:grid-cols-[5rem_4rem_1fr] ${rule.applicable ? '' : 'text-slate-500 dark:text-slate-400'}`}>
                  <span>{rule.label}</span>
                  <span className="font-medium tabular-nums">{rule.applicable ? `${Math.round(rule.satisfaction * 100)} 分` : '不适用'}</span>
                  <p className="col-span-full text-xs leading-5 text-slate-500 @xl:col-span-1 dark:text-slate-400">{rule.explanation}</p>
                </li>
              ))}
            </ul>
          </section>
        )}
        <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-500 dark:text-slate-400">
          <span>{strategy === 'FUSED' ? '规则权重' : '配置权重（未融合）'} α = {evaluation.alpha}</span>
          <span>规则版本：{evaluation.ruleVersion}</span>
          <span>提示词版本：{evaluation.promptVersion}</span>
        </div>
      </div>
    </details>
  );
}
