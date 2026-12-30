import type { StarElement, StarElementKey, StarElements } from '../types/interview';

export const STAR_KEYS = ['situation', 'task', 'action', 'result'] as const;

interface EvidenceRange {
  start: number;
  end: number;
}

export function getStarElement(elements: StarElements, key: StarElementKey) {
  return elements.missing.includes(key) ? null : elements[key];
}

// 后端按 UTF-16 的 [start, end) 标注，始终从未裁剪的回答中取原文。
export function getEvidenceRange(element: StarElement | null, answer: string): EvidenceRange | null {
  if (!element?.evidenceValid || !element.evidence) return null;
  const { evidenceStart: start, evidenceEnd: end } = element;
  if (start == null || end == null || !Number.isInteger(start) || !Number.isInteger(end)
    || start < 0 || start >= end || end > answer.length) {
    return null;
  }
  return { start, end };
}

export function getHighlightRanges(elements: StarElements, answer: string): EvidenceRange[] {
  const ranges = STAR_KEYS.map(key => getEvidenceRange(getStarElement(elements, key), answer))
    .filter((range): range is EvidenceRange => range !== null)
    .sort((a, b) => a.start - b.start);

  const merged: EvidenceRange[] = [];
  for (const range of ranges) {
    const previous = merged[merged.length - 1];
    if (previous && range.start < previous.end) {
      previous.end = Math.max(previous.end, range.end);
    } else {
      merged.push(range);
    }
  }
  return merged;
}
