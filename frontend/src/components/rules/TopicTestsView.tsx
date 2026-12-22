import { ArrowLeft, BookOpen, Play, SearchX } from 'lucide-react';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { EXAMS_BY_LANGUAGE } from '../../data/exams';
import { RULES_BY_LANGUAGE } from '../../data/rules';
import { useAppStore } from '../../store/useAppStore';
import type { ExamQuestion, QuizAnswerRecord, RuleItem, TopicFilter } from '../../types';
import { pluralizeQuestions, prepareQuestionForRun, shuffle } from '../../utils/quiz';
import { ExamResults } from '../exams/ExamResults';
import { QuizRunner } from '../exams/QuizRunner';
import { RuleCard } from './RuleCard';

type TopicPhase = 'catalog' | 'theory' | 'running' | 'results';

interface TopicTestsViewProps {
  initialTestRuleId?: string | null;
  onConsumeInitialRule?: () => void;
}

const FILTER_OPTIONS: { id: TopicFilter; label: string }[] = [
  { id: 'all', label: 'Все' },
  { id: 'tenses', label: 'Времена' },
  { id: 'other', label: 'Другие правила' },
];

const SESSION_MAX_QUESTIONS = 10;

function matchesTopicQuery(rule: RuleItem, query: string): boolean {
  if (!query) return true;
  const formulaText = rule.formula.map((t) => t.text).join('');
  const haystack = [rule.title, rule.level, rule.category, formulaText, ...rule.signalWords]
    .join(' ')
    .toLowerCase();
  return haystack.includes(query);
}

export function TopicTestsView({
  initialTestRuleId = null,
  onConsumeInitialRule,
}: TopicTestsViewProps) {
  const {
    language,
    searchQuery,
    setSearchQuery,
    masteredQuestionIds,
    markQuestionsSeen,
    markQuestionsMastered,
    recordExamResult,
  } = useAppStore();

  const rules = RULES_BY_LANGUAGE[language];
  const examQuestions = EXAMS_BY_LANGUAGE[language].questions;

  const [topicFilter, setTopicFilter] = useState<TopicFilter>('all');
  const [phase, setPhase] = useState<TopicPhase>('catalog');
  const [activeRuleId, setActiveRuleId] = useState<string | null>(null);
  const [sessionQuestions, setSessionQuestions] = useState<ExamQuestion[]>([]);
  const [results, setResults] = useState<QuizAnswerRecord[]>([]);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const lastSessionIdsRef = useRef<Set<string>>(new Set());

  const questionsByRule = useMemo(() => {
    const map = new Map<string, ExamQuestion[]>();
    for (const q of examQuestions) {
      if (!q.ruleId) continue;
      const bucket = map.get(q.ruleId);
      if (bucket) {
        bucket.push(q);
      } else {
        map.set(q.ruleId, [q]);
      }
    }
    return map;
  }, [examQuestions]);

  const masteredSet = useMemo(() => new Set(masteredQuestionIds), [masteredQuestionIds]);

  const activeRule = useMemo(
    () => (activeRuleId ? rules.find((r) => r.id === activeRuleId) ?? null : null),
    [activeRuleId, rules]
  );

  const startTopicTest = useCallback(
    (rule: RuleItem) => {
      const pool = questionsByRule.get(rule.id) ?? [];
      if (pool.length === 0) return;

      const size = Math.min(SESSION_MAX_QUESTIONS, pool.length);
      const unmastered = pool.filter((q) => !masteredSet.has(q.id));
      const mastered = pool.filter((q) => masteredSet.has(q.id));

      let picked = shuffle(unmastered).slice(0, size);
      if (picked.length < size && mastered.length > 0) {
        const freshMastered = mastered.filter((q) => !lastSessionIdsRef.current.has(q.id));
        picked = [...picked, ...shuffle(freshMastered)].slice(0, size);
      }
      if (picked.length < size && mastered.length > 0) {
        const pickedIds = new Set(picked.map((q) => q.id));
        const extra = mastered.filter((q) => !pickedIds.has(q.id));
        picked = [...picked, ...shuffle(extra)].slice(0, size);
      }

      lastSessionIdsRef.current = new Set(picked.map((q) => q.id));
      setActiveRuleId(rule.id);
      setSessionQuestions(picked.map(prepareQuestionForRun));
      setResults([]);
      setElapsedSeconds(0);
      setPhase('running');
    },
    [masteredSet, questionsByRule]
  );

  useEffect(() => {
    setTopicFilter('all');
    setPhase('catalog');
    setActiveRuleId(null);
    setSessionQuestions([]);
    setResults([]);
    setElapsedSeconds(0);
    lastSessionIdsRef.current = new Set();
  }, [language]);

  useEffect(() => {
    if (!initialTestRuleId) return;
    const rule = rules.find((r) => r.id === initialTestRuleId);
    if (rule) {
      startTopicTest(rule);
    }
    onConsumeInitialRule?.();
  }, [initialTestRuleId, onConsumeInitialRule, rules, startTopicTest]);

  const filterCounts = useMemo<Record<TopicFilter, number>>(
    () => ({
      all: rules.length,
      tenses: rules.filter((r) => r.category === 'tenses').length,
      other: rules.filter((r) => r.category !== 'tenses').length,
    }),
    [rules]
  );

  const normalizedQuery = searchQuery.trim().toLowerCase();

  const visibleRules = useMemo(
    () =>
      rules.filter((rule) => {
        const categoryOk =
          topicFilter === 'all'
            ? true
            : topicFilter === 'tenses'
              ? rule.category === 'tenses'
              : rule.category !== 'tenses';
        return categoryOk && matchesTopicQuery(rule, normalizedQuery);
      }),
    [normalizedQuery, rules, topicFilter]
  );

  const handleComplete = useCallback(
    (finalRecords: QuizAnswerRecord[], duration: number) => {
      const score = finalRecords.filter((r) => r.isCorrect).length;
      markQuestionsSeen(finalRecords.map((r) => r.question.id));
      markQuestionsMastered(
        finalRecords.filter((r) => r.isCorrect).map((r) => r.question.id)
      );
      setResults(finalRecords);
      setElapsedSeconds(duration);
      setPhase('results');
      if (activeRule) {
        recordExamResult({
          id: `topic-${Date.now()}`,
          language,
          trackName: activeRule.title,
          level: activeRule.level,
          mode: 'quick',
          score,
          total: finalRecords.length,
          durationSeconds: duration,
          completedAt: new Date().toISOString(),
        });
      }
    },
    [activeRule, language, markQuestionsMastered, markQuestionsSeen, recordExamResult]
  );

  if (phase === 'running' && activeRule && sessionQuestions.length > 0) {
    return (
      <QuizRunner
        questions={sessionQuestions}
        mode="quick"
        trackName={activeRule.title}
        durationSeconds={300}
        onComplete={handleComplete}
        onExit={() => setPhase('catalog')}
      />
    );
  }

  if (phase === 'results' && activeRule) {
    return (
      <ExamResults
        trackName={activeRule.title}
        mode="quick"
        records={results}
        elapsedSeconds={elapsedSeconds}
        backLabel="К темам"
        onRetry={() => startTopicTest(activeRule)}
        onBack={() => setPhase('catalog')}
      />
    );
  }

  if (phase === 'theory' && activeRule) {
    const poolSize = questionsByRule.get(activeRule.id)?.length ?? 0;
    return (
      <div className="space-y-3">
        <div className="flex items-center justify-between gap-2">
          <button
            type="button"
            onClick={() => setPhase('catalog')}
            className="inline-flex items-center gap-1.5 rounded-lg border border-[#262626] bg-[#141414] px-3 py-2 text-xs font-medium text-[#E4E4E7] transition-colors hover:border-[#3F3F46] hover:text-white"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            К темам
          </button>
          <button
            type="button"
            disabled={poolSize === 0}
            onClick={() => startTopicTest(activeRule)}
            className="inline-flex items-center gap-1.5 rounded-lg bg-[#E4E4E7] px-3.5 py-2 text-xs font-semibold text-[#0A0A0A] transition-colors hover:bg-white disabled:opacity-40"
          >
            <Play className="h-3.5 w-3.5 fill-current" />
            Пройти тест
          </button>
        </div>
        <RuleCard rule={activeRule} />
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex gap-1.5 overflow-x-auto pb-0.5 [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
        {FILTER_OPTIONS.map((option) => {
          const isActive = topicFilter === option.id;
          return (
            <button
              key={option.id}
              type="button"
              onClick={() => setTopicFilter(option.id)}
              className={`inline-flex shrink-0 items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-medium transition-colors ${
                isActive
                  ? 'border-[#E4E4E7] bg-[#E4E4E7] text-[#0A0A0A]'
                  : 'border-[#262626] bg-[#141414] text-[#A1A1AA] hover:border-[#3F3F46] hover:text-white'
              }`}
            >
              <span>{option.label}</span>
              <span
                className={`font-mono text-[11px] ${
                  isActive ? 'text-[#0A0A0A]/70' : 'text-[#71717A]'
                }`}
              >
                {filterCounts[option.id]}
              </span>
            </button>
          );
        })}
      </div>

      {visibleRules.length === 0 ? (
        <div className="flex flex-col items-center justify-center gap-3 rounded-xl border border-[#262626] bg-[#141414] px-6 py-10 text-center">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg border border-[#262626] bg-[#1C1C1E] text-[#A1A1AA]">
            <SearchX className="h-5 w-5" />
          </div>
          <div className="space-y-1">
            <h2 className="text-sm font-semibold text-white">Темы не найдены</h2>
            <p className="text-xs text-[#A1A1AA]">
              По текущему фильтру нет подходящих правил.
            </p>
          </div>
          <button
            type="button"
            onClick={() => {
              setTopicFilter('all');
              setSearchQuery('');
            }}
            className="rounded-lg bg-[#E4E4E7] px-3.5 py-1.5 text-xs font-semibold text-[#0A0A0A] transition-colors hover:bg-white"
          >
            Сбросить фильтры
          </button>
        </div>
      ) : (
        <div className="space-y-3">
          {visibleRules.map((rule) => {
            const pool = questionsByRule.get(rule.id) ?? [];
            const total = pool.length;
            const masteredCount = pool.reduce(
              (acc, q) => acc + (masteredSet.has(q.id) ? 1 : 0),
              0
            );
            const progressPct = total > 0 ? Math.round((masteredCount / total) * 100) : 0;
            const isTense = rule.category === 'tenses';

            return (
              <article
                key={rule.id}
                className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-3"
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="space-y-1 min-w-0">
                    <h3 className="text-sm font-semibold text-white leading-snug">
                      {rule.title}
                    </h3>
                    <div className="flex flex-wrap items-center gap-1.5 text-[11px]">
                      <span className="rounded-md border border-[#262626] bg-[#1C1C1E] px-1.5 py-0.5 font-mono text-[#E4E4E7]">
                        {rule.level}
                      </span>
                      <span className="rounded-md border border-[#262626] bg-[#1C1C1E] px-1.5 py-0.5 text-[#A1A1AA]">
                        {isTense ? 'Время' : 'Правило'}
                      </span>
                      <span className="text-[#71717A]">{pluralizeQuestions(total)}</span>
                    </div>
                  </div>
                </div>

                <div className="space-y-1.5">
                  <div className="flex items-center justify-between text-[11px]">
                    <span className="text-[#A1A1AA]">
                      Пройдено без ошибок:{' '}
                      <span className="font-mono text-[#E4E4E7]">
                        {masteredCount}/{total}
                      </span>
                    </span>
                    <span className="font-mono text-[#71717A]">{progressPct}%</span>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-[#1C1C1E]">
                    <div
                      className="h-full rounded-full bg-[#22C55E] transition-all duration-300"
                      style={{ width: `${progressPct}%` }}
                    />
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-2 pt-0.5">
                  <button
                    type="button"
                    onClick={() => {
                      setActiveRuleId(rule.id);
                      setPhase('theory');
                    }}
                    className="inline-flex items-center justify-center gap-1.5 rounded-lg border border-[#262626] bg-[#1C1C1E] py-2 text-xs font-medium text-[#E4E4E7] transition-colors hover:border-[#3F3F46] hover:text-white"
                  >
                    <BookOpen className="h-3.5 w-3.5" />
                    Теория
                  </button>
                  <button
                    type="button"
                    disabled={total === 0}
                    onClick={() => startTopicTest(rule)}
                    className="inline-flex items-center justify-center gap-1.5 rounded-lg bg-[#E4E4E7] py-2 text-xs font-semibold text-[#0A0A0A] transition-colors hover:bg-white disabled:opacity-40"
                  >
                    <Play className="h-3.5 w-3.5 fill-current" />
                    Пройти тест
                  </button>
                </div>
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
}
