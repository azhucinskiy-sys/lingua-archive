import type { CompareItem, Language, RuleItem } from '../../types';
import compareData from './compare.json';
import deData from './de.json';
import enData from './en.json';
import frData from './fr.json';

export const RULES_BY_LANGUAGE: Record<Language, RuleItem[]> = {
  EN: enData as RuleItem[],
  DE: deData as RuleItem[],
  FR: frData as RuleItem[],
};

export const COMPARE_ITEMS: CompareItem[] = compareData as CompareItem[];
