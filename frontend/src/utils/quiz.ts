import type { ExamQuestion } from '../types';

export function shuffle<T>(list: T[]): T[] {
  const copy = [...list];
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

export function prepareQuestionForRun(q: ExamQuestion): ExamQuestion {
  const cloned: ExamQuestion = { ...q };
  if (q.options && q.options.length > 0) {
    cloned.options = shuffle(q.options);
  }
  if (q.type === 'word-order' && q.tokens && q.tokens.length > 0) {
    let shuffledTokens = shuffle(q.tokens);
    if (q.tokens.length > 2) {
      for (let attempt = 0; attempt < 8; attempt += 1) {
        if (shuffledTokens.join(' ') !== q.correctAnswer) break;
        shuffledTokens = shuffle(q.tokens);
      }
    }
    cloned.tokens = shuffledTokens;
  }
  return cloned;
}

export function pluralizeQuestions(count: number): string {
  const abs = Math.abs(count);
  const mod100 = abs % 100;
  const mod10 = abs % 10;
  if (mod100 >= 11 && mod100 <= 14) {
    return `${count} вопросов`;
  }
  if (mod10 === 1) {
    return `${count} вопрос`;
  }
  if (mod10 >= 2 && mod10 <= 4) {
    return `${count} вопроса`;
  }
  return `${count} вопросов`;
}
