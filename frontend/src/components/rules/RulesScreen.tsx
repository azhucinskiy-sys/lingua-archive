import { SearchX } from 'lucide-react';
import { useMemo, useState } from 'react';
import { EXAMS_BY_LANGUAGE } from '../../data/exams';
import { COMPARE_ITEMS, RULES_BY_LANGUAGE } from '../../data/rules';
import { useAppStore } from '../../store/useAppStore';
import type { CompareItem, RuleFilter, RuleItem } from '../../types';
import { CompareView } from './CompareView';
import { RuleCard } from './RuleCard';
import { RuleFilters } from './RuleFilters';
import { TopicTestsView } from './TopicTestsView';

type RulesSubView = 'guide' | 'topics';

function matchesRuleQuery(rule: RuleItem, query: string): boolean {
  if (!query) return true;
  const formulaText = rule.formula.map((token) => token.text).join('');
  const haystack = [
    rule.title,
    rule.level,
    rule.category,
    formulaText,
    ...rule.usage,
    ...rule.signalWords,
    rule.commonMistake.wrong,
    rule.commonMistake.right,
    rule.commonMistake.explanation,
  ]
    .join(' ')
    .toLowerCase();
  return haystack.includes(query);
}

function matchesCompareQuery(item: CompareItem, query: string): boolean {
  if (!query) return true;
  const haystack = [
    item.topic,
    item.category,
    item.summary,
    ...item.blocks.flatMap((block) => [
      block.language,
      block.title,
      block.level,
      block.formula,
      block.example,
      block.note,
    ]),
  ]
    .join(' ')
    .toLowerCase();
  return haystack.includes(query);
}

export function RulesScreen() {
  const { language, ruleFilter, setRuleFilter, searchQuery, setSearchQuery } = useAppStore();
  const [subView, setSubView] = useState<RulesSubView>('guide');
  const [pendingTestRuleId, setPendingTestRuleId] = useState<string | null>(null);
  const normalizedQuery = searchQuery.trim().toLowerCase();
  const languageRules = RULES_BY_LANGUAGE[language];

  const questionCountsByRule = useMemo(() => {
    const map = new Map<string, number>();
    for (const q of EXAMS_BY_LANGUAGE[language].questions) {
      if (!q.ruleId) continue;
      map.set(q.ruleId, (map.get(q.ruleId) ?? 0) + 1);
    }
    return map;
  }, [language]);

  const counts = useMemo<Record<RuleFilter, number>>(
    () => ({
      all: languageRules.length,
      tenses: languageRules.filter((r) => r.category === 'tenses').length,
      grammar: languageRules.filter((r) => r.category === 'grammar').length,
      syntax: languageRules.filter((r) => r.category === 'syntax').length,
      compare: COMPARE_ITEMS.length,
    }),
    [languageRules]
  );

  const filteredRules = useMemo(() => {
    if (ruleFilter === 'compare') return [];
    return languageRules.filter((rule) => {
      const categoryOk = ruleFilter === 'all' || rule.category === ruleFilter;
      return categoryOk && matchesRuleQuery(rule, normalizedQuery);
    });
  }, [languageRules, ruleFilter, normalizedQuery]);

  const filteredCompare = useMemo(() => {
    if (ruleFilter !== 'compare') return [];
    return COMPARE_ITEMS.filter((item) => matchesCompareQuery(item, normalizedQuery));
  }, [ruleFilter, normalizedQuery]);

  const hasActiveFilter = ruleFilter !== 'all' || normalizedQuery.length > 0;
  const isCompare = ruleFilter === 'compare';
  const shownCount = isCompare ? filteredCompare.length : filteredRules.length;
  const totalCount = isCompare ? COMPARE_ITEMS.length : languageRules.length;

  const handleReset = () => {
    setRuleFilter('all');
    setSearchQuery('');
  };

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 rounded-xl border border-[#262626] bg-[#141414] p-1">
        <button
          type="button"
          onClick={() => setSubView('guide')}
          className={`rounded-lg py-2 text-xs font-semibold transition-colors ${
            subView === 'guide'
              ? 'bg-[#E4E4E7] text-[#0A0A0A]'
              : 'text-[#A1A1AA] hover:text-white'
          }`}
        >
          Справочник
        </button>
        <button
          type="button"
          onClick={() => setSubView('topics')}
          className={`rounded-lg py-2 text-xs font-semibold transition-colors ${
            subView === 'topics'
              ? 'bg-[#E4E4E7] text-[#0A0A0A]'
              : 'text-[#A1A1AA] hover:text-white'
          }`}
        >
          Тесты по темам
        </button>
      </div>

      {subView === 'topics' ? (
        <TopicTestsView
          initialTestRuleId={pendingTestRuleId}
          onConsumeInitialRule={() => setPendingTestRuleId(null)}
        />
      ) : (
        <>
          <RuleFilters counts={counts} />

          <div className="flex items-center justify-between gap-2 px-0.5 text-xs text-[#A1A1AA]">
            <span>
              {isCompare ? (
                <>
                  Сравнений: <span className="font-mono text-[#E4E4E7]">{shownCount}</span> из{' '}
                  <span className="font-mono text-[#E4E4E7]">{totalCount}</span>
                </>
              ) : (
                <>
                  Показано <span className="font-mono text-[#E4E4E7]">{shownCount}</span> из{' '}
                  <span className="font-mono text-[#E4E4E7]">{totalCount}</span> ·{' '}
                  <span className="font-mono text-[#E4E4E7]">{language}</span>
                </>
              )}
            </span>

            {hasActiveFilter && (
              <button
                type="button"
                onClick={handleReset}
                className="text-xs font-medium text-[#E4E4E7] underline underline-offset-4 hover:text-white"
              >
                Сбросить
              </button>
            )}
          </div>

          {shownCount === 0 ? (
            <div className="flex flex-col items-center justify-center gap-3 rounded-xl border border-[#262626] bg-[#141414] px-6 py-10 text-center">
              <div className="flex h-10 w-10 items-center justify-center rounded-lg border border-[#262626] bg-[#1C1C1E] text-[#A1A1AA]">
                <SearchX className="h-5 w-5" />
              </div>
              <div className="space-y-1">
                <h2 className="text-sm font-semibold text-white">Ничего не найдено</h2>
                <p className="text-xs text-[#A1A1AA]">
                  По запросу{' '}
                  <span className="font-mono text-[#E4E4E7]">«{searchQuery.trim()}»</span> нет
                  совпадений в текущем разделе.
                </p>
              </div>
              <button
                type="button"
                onClick={handleReset}
                className="rounded-lg bg-[#E4E4E7] px-3.5 py-1.5 text-xs font-semibold text-[#0A0A0A] transition-colors hover:bg-white"
              >
                Сбросить фильтры
              </button>
            </div>
          ) : isCompare ? (
            <CompareView items={filteredCompare} />
          ) : (
            <div className="space-y-4">
              {filteredRules.map((rule) => (
                <RuleCard
                  key={rule.id}
                  rule={rule}
                  questionCount={questionCountsByRule.get(rule.id) ?? 0}
                  onStartTest={() => {
                    setPendingTestRuleId(rule.id);
                    setSubView('topics');
                  }}
                />
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}
