import type { Language, VocabCard } from '../../types';

const vocabCache: Partial<Record<Language, VocabCard[]>> = {};

export const VOCAB_CATEGORY_LABELS: Record<string, string> = {
  'my-words': 'Мои слова',
  verbs: 'Глаголы',
  daily: 'Быт',
  academic: 'Академическое',
  phrases: 'Фразы',
  society: 'Общество',
  travel: 'Поездки',
  culture: 'Культура',
  phrasal: 'Фразовые',
  idioms: 'Идиомы',
  linkers: 'Связки',
  work: 'Работа',
  food: 'Еда',
};

export function getCachedVocabDeck(language: Language): VocabCard[] | undefined {
  return vocabCache[language];
}

export async function loadVocabDeck(language: Language): Promise<VocabCard[]> {
  const cached = vocabCache[language];
  if (cached) return cached;

  let moduleData: { default: unknown };
  switch (language) {
    case 'EN':
      moduleData = await import('./en.json');
      break;
    case 'DE':
      moduleData = await import('./de.json');
      break;
    case 'FR':
      moduleData = await import('./fr.json');
      break;
    case 'BG':
      moduleData = await import('./bg.json');
      break;
  }

  const deck = moduleData.default as VocabCard[];
  vocabCache[language] = deck;
  return deck;
}
