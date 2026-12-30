import assert from 'node:assert/strict';
import test from 'node:test';
import type { StarElement, StarElements } from '../types/interview';
import { getEvidenceRange, getHighlightRanges } from './starEvidence.ts';

const answer = '🚀 我负责提升 QPS，最终达到 3000';

function element(start: number, end: number): StarElement {
  return {
    summary: '提升吞吐量',
    confidence: 0.9,
    evidence: answer.slice(start, end),
    evidenceValid: true,
    evidenceStart: start,
    evidenceEnd: end,
  };
}

test('按原文 UTF-16 下标排序，合并交叠和包含区间，保留相邻区间', () => {
  const elements: StarElements = {
    situation: element(3, 8),
    task: element(0, 5),
    action: element(4, 6),
    result: element(8, answer.length),
    missing: [],
  };
  const ranges = getHighlightRanges(elements, answer);
  assert.deepEqual(ranges.map(({ start, end }) => answer.slice(start, end)), ['🚀 我负责提升', ' QPS，最终达到 3000']);
});

test('无效、缺失或越界的证据不高亮，不影响其余要素', () => {
  assert.deepEqual(getHighlightRanges({
    situation: { ...element(0, 3), evidenceValid: false, evidence: null },
    task: null,
    action: element(3, 6),
    result: element(8, answer.length + 1),
    missing: ['task'],
  }, answer), [{ start: 3, end: 6 }]);
});

test('缺少定位信息、非法偏移量或证据未通过验证时不引用原文', () => {
  const valid = element(3, 6);
  for (const invalid of [
    { evidenceStart: null }, { evidenceEnd: null }, { evidenceStart: -1 }, { evidenceStart: 1.5 },
    { evidenceEnd: 3 }, { evidenceEnd: 2 }, { evidenceEnd: Infinity }, { evidenceValid: false },
    { evidence: null },
  ]) {
    assert.equal(getEvidenceRange({ ...valid, ...invalid }, answer), null);
  }
  assert.equal(getEvidenceRange(valid, ''), null);
});
