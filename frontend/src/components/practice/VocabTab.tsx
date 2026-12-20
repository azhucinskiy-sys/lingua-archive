import { CheckCircle2, Clock, Loader2, Plus, RotateCcw, Sparkles, Trash2 } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import {
  getCachedVocabDeck,
  loadVocabDeck,
  VOCAB_CATEGORY_LABELS,
} from '../../data/vocab';
import {
  DAILY_NEW_VOCAB_LIMIT,
  formatTimeUntilReview,
  getNextSrsIntervalLabel,
  getVocabEasyIntervalLabel,
  useAppStore,
} from '../../store/useAppStore';
import type {
  CefrLevel,
  Language,
  SrsStage,
  VocabCard,
  VocabLevel,
  VocabLevelFilter,
  VocabRating,
} from '../../types';

const LEVEL_FILTERS: { id: VocabLevelFilter; label: string }[] = [
  { id: 'all', label: 'Все' },
  { id: 'a1-a2', label: 'A1–A2' },
  { id: 'b1', label: 'B1' },
  { id: 'b2-c1', label: 'B2–C1' },
];

function normalizeCefrToVocabLevel(level: CefrLevel | undefined, language: Language): VocabLevel {
  if (level === 'A1') return 'A1';
  if (level === 'A2' || level === 'A2+') return 'A2';
  if (level === 'B1' || level === 'B1+') return 'B1';
  if (level === 'B2' || level === 'B2+') return 'B2';
  if (level === 'C1') return 'C1';
  return language === 'FR' || language === 'BG' ? 'A2' : 'B1';
}

function matchesLevelFilter(level: VocabLevel, filter: VocabLevelFilter): boolean {
  if (filter === 'all') return true;
  if (filter === 'a1-a2') return level === 'A1' || level === 'A2';
  if (filter === 'b1') return level === 'B1';
  return level === 'B2' || level === 'C1';
}

export function VocabTab() {
  const {
    language,
    vocabulary,
    removeVocabItem,
    vocabSrs,
    vocabDailyNewCount,
    rateVocabCard,
    nowMs,
  } = useAppStore();

  const [deck, setDeck] = useState<VocabCard[]>(() => getCachedVocabDeck(language) ?? []);
  const [loading, setLoading] = useState(() => !getCachedVocabDeck(language));
  const [loadError, setLoadError] = useState<string | null>(null);
  const [levelFilter, setLevelFilter] = useState<VocabLevelFilter>('all');
  const [categoryFilter, setCategoryFilter] = useState<string>('all');
  const [flipped, setFlipped] = useState(false);
  const [extraNewToday, setExtraNewToday] = useState(0);

  useEffect(() => {
    let active = true;
    const cached = getCachedVocabDeck(language);
    if (cached) {
      setDeck(cached);
      setLoading(false);
      setLoadError(null);
    } else {
      setLoading(true);
      setLoadError(null);
      loadVocabDeck(language)
        .then((loaded) => {
          if (!active) return;
          setDeck(loaded);
          setLoading(false);
        })
        .catch(() => {
          if (!active) return;
          setLoadError('Не удалось загрузить словарь.');
          setLoading(false);
        });
    }
    setLevelFilter('all');
    setCategoryFilter('all');
    setFlipped(false);
    setExtraNewToday(0);
    return () => {
      active = false;
    };
  }, [language]);

  const myWordsCards = useMemo<VocabCard[]>(
    () =>
      vocabulary
        .filter((item) => item.language === language)
        .map((item) => ({
          id: item.id,
          term: item.word,
          translation: item.translation,
          example: item.context ? `Из чтения: ${item.context}` : item.partOfSpeech,
          level: normalizeCefrToVocabLevel(item.level, language),
          category: 'my-words',
          isCustom: true,
        })),
    [vocabulary, language]
  );

  const allCards = useMemo<VocabCard[]>(
    () => [...myWordsCards, ...deck],
    [myWordsCards, deck]
  );

  const categories = useMemo(() => {
    const counts = new Map<string, number>();
    for (const card of deck) {
      counts.set(card.category, (counts.get(card.category) ?? 0) + 1);
    }
    const items: { id: string; label: string; count: number }[] = [
      { id: 'all', label: 'Все', count: allCards.length },
      { id: 'my-words', label: 'Мои слова', count: myWordsCards.length },
    ];
    for (const [id, count] of counts.entries()) {
      items.push({
        id,
        label: VOCAB_CATEGORY_LABELS[id] ?? id,
        count,
      });
    }
    return items;
  }, [allCards.length, deck, myWordsCards.length]);

  const filteredCards = useMemo(
    () =>
      allCards.filter(
        (card) =>
          matchesLevelFilter(card.level, levelFilter) &&
          (categoryFilter === 'all' || card.category === categoryFilter)
      ),
    [allCards, levelFilter, categoryFilter]
  );

  const dailyLimit = DAILY_NEW_VOCAB_LIMIT + extraNewToday;
  const remainingNewQuota = Math.max(0, dailyLimit - vocabDailyNewCount);

  const { dueCards, newCards, unseenTotal, masteredCount, nextUpcomingAt } = useMemo(() => {
    const due: VocabCard[] = [];
    const unseen: VocabCard[] = [];
    let mastered = 0;
    let earliestFuture = Number.POSITIVE_INFINITY;

    for (const card of filteredCards) {
      const rec = vocabSrs[card.id];
      if (!rec) {
        unseen.push(card);
        continue;
      }
      if (rec.mastered) {
        mastered += 1;
        continue;
      }
      if (rec.nextReviewAt <= nowMs) {
        due.push(card);
      } else if (rec.nextReviewAt < earliestFuture) {
        earliestFuture = rec.nextReviewAt;
      }
    }

    due.sort((a, b) => {
      const ra = vocabSrs[a.id];
      const rb = vocabSrs[b.id];
      const diff = (ra?.nextReviewAt ?? 0) - (rb?.nextReviewAt ?? 0);
      if (diff !== 0) return diff;
      return (ra?.lastReviewedAt ?? 0) - (rb?.lastReviewedAt ?? 0);
    });

    const slicedNew = unseen.slice(0, remainingNewQuota);
    return {
      dueCards: due,
      newCards: slicedNew,
      unseenTotal: unseen.length,
      masteredCount: mastered,
      nextUpcomingAt: Number.isFinite(earliestFuture) ? earliestFuture : null,
    };
  }, [filteredCards, vocabSrs, nowMs, remainingNewQuota]);

  const activeQueue = useMemo(() => [...dueCards, ...newCards], [dueCards, newCards]);
  const currentCard = activeQueue[0] ?? null;
  const currentCardId = currentCard?.id ?? null;

  useEffect(() => {
    setFlipped(false);
  }, [currentCardId, levelFilter, categoryFilter]);

  const currentRecord = currentCard ? vocabSrs[currentCard.id] : undefined;
  const currentStage: SrsStage = currentRecord?.stage ?? 0;

  const handleRate = (rating: VocabRating) => {
    if (!currentCard) return;
    setFlipped(false);
    rateVocabCard(currentCard.id, language, rating);
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center rounded-xl border border-[#262626] bg-[#141414] py-14 text-center space-y-2">
        <Loader2 className="h-5 w-5 animate-spin text-[#E4E4E7]" />
        <p className="text-xs text-[#A1A1AA]">Загрузка словаря {language}…</p>
      </div>
    );
  }

  if (loadError) {
    return (
      <div className="rounded-xl border border-[#EF4444]/30 bg-[#EF4444]/10 p-5 text-center space-y-2">
        <p className="text-sm font-medium text-[#FCA5A5]">{loadError}</p>
        <p className="text-xs text-[#A1A1AA]">Проверьте соединение и обновите страницу.</p>
      </div>
    );
  }

  return (
    <div className="space-y-3.5">
      {/* Level filter */}
      <div className="grid grid-cols-4 gap-1 rounded-lg border border-[#262626] bg-[#141414] p-1">
        {LEVEL_FILTERS.map((filter) => {
          const active = levelFilter === filter.id;
          return (
            <button
              key={filter.id}
              type="button"
              onClick={() => setLevelFilter(filter.id)}
              className={`rounded-md py-1.5 text-[11px] font-semibold transition-colors ${
                active
                  ? 'bg-[#E4E4E7] text-[#0A0A0A]'
                  : 'text-[#A1A1AA] hover:text-white'
              }`}
            >
              {filter.label}
            </button>
          );
        })}
      </div>

      {/* Category filter chips */}
      <div className="no-scrollbar flex items-center gap-1.5 overflow-x-auto pb-0.5">
        {categories.map((cat) => {
          const active = categoryFilter === cat.id;
          return (
            <button
              key={cat.id}
              type="button"
              onClick={() => setCategoryFilter(cat.id)}
              className={`shrink-0 rounded-full px-2.5 py-1 text-[11px] transition-colors ${
                active
                  ? 'bg-[#E4E4E7] font-semibold text-[#0A0A0A]'
                  : 'border border-[#262626] bg-[#141414] font-medium text-[#A1A1AA] hover:text-white'
              }`}
            >
              {cat.label}
              <span className={`ml-1 font-mono text-[10px] ${active ? 'opacity-70' : 'text-[#71717A]'}`}>
                {cat.count}
              </span>
            </button>
          );
        })}
      </div>

      {/* Compact SRS counters */}
      <div className="flex items-center justify-between gap-2 rounded-lg border border-[#262626] bg-[#141414] px-3 py-2 text-[11px] text-[#A1A1AA]">
        <span>
          Повторить:{' '}
          <strong className={`font-mono ${dueCards.length > 0 ? 'text-[#FCD34D]' : 'text-white'}`}>
            {dueCards.length}
          </strong>
        </span>
        <span>
          Новые:{' '}
          <strong className="font-mono text-white">
            {vocabDailyNewCount}/{dailyLimit}
          </strong>
        </span>
        <span>
          Освоено:{' '}
          <strong className="font-mono text-[#86EFAC]">
            {masteredCount}/{filteredCards.length}
          </strong>
        </span>
      </div>

      {/* Active flashcard or empty state */}
      {!currentCard ? (
        <section className="rounded-xl border border-[#262626] bg-[#141414] p-6 text-center space-y-3.5">
          {filteredCards.length === 0 ? (
            <>
              <div className="space-y-1">
                <h3 className="text-sm font-semibold text-white">
                  Нет карточек по выбранному фильтру
                </h3>
                <p className="text-xs text-[#A1A1AA]">
                  {categoryFilter === 'my-words'
                    ? 'Добавляйте слова во вкладке Reading — они появятся здесь.'
                    : 'Попробуйте выбрать другой уровень или категорию.'}
                </p>
              </div>
              <button
                type="button"
                onClick={() => {
                  setLevelFilter('all');
                  setCategoryFilter('all');
                }}
                className="inline-flex items-center justify-center rounded-lg border border-[#262626] bg-[#1C1C1E] px-4 py-2 text-xs font-semibold text-white hover:border-[#3F3F46]"
              >
                Сбросить фильтры
              </button>
            </>
          ) : remainingNewQuota === 0 && unseenTotal > 0 ? (
            <>
              <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-full border border-[#22C55E]/30 bg-[#22C55E]/10 text-[#22C55E]">
                <CheckCircle2 className="h-5 w-5" />
              </div>
              <div className="space-y-1">
                <h3 className="text-sm font-semibold text-white">
                  Дневной лимит новых слов ({dailyLimit}) выполнен
                </h3>
                <p className="text-xs text-[#A1A1AA]">
                  В очереди осталось новых карточек:{' '}
                  <span className="font-mono text-white">{unseenTotal}</span>.
                  {nextUpcomingAt !== null && (
                    <>
                      {' '}
                      Ближайшее повторение:{' '}
                      <span className="font-mono text-[#E4E4E7]">
                        {formatTimeUntilReview(nextUpcomingAt, nowMs)}
                      </span>
                      .
                    </>
                  )}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setExtraNewToday((prev) => prev + 10)}
                className="inline-flex items-center justify-center gap-1.5 rounded-lg bg-[#E4E4E7] px-4 py-2.5 text-xs font-semibold text-[#0A0A0A] hover:bg-white"
              >
                <Plus className="h-3.5 w-3.5" />
                +10 новых сегодня
              </button>
            </>
          ) : (
            <>
              <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-full border border-[#262626] bg-[#1C1C1E] text-[#E4E4E7]">
                <Clock className="h-5 w-5" />
              </div>
              <div className="space-y-1">
                <h3 className="text-sm font-semibold text-white">На сейчас всё повторено</h3>
                <p className="text-xs text-[#A1A1AA]">
                  Освоено:{' '}
                  <span className="font-mono text-[#86EFAC]">
                    {masteredCount}/{filteredCards.length}
                  </span>
                  {nextUpcomingAt !== null && (
                    <>
                      {' '}
                      · следующее повторение{' '}
                      <span className="font-mono text-white">
                        {formatTimeUntilReview(nextUpcomingAt, nowMs)}
                      </span>
                    </>
                  )}
                </p>
              </div>
            </>
          )}
        </section>
      ) : (
        <div className="space-y-3">
          <div
            role="button"
            tabIndex={0}
            aria-label={flipped ? 'Скрыть перевод' : 'Показать перевод'}
            onClick={() => setFlipped((prev) => !prev)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                setFlipped((prev) => !prev);
              }
            }}
            className="min-h-[248px] cursor-pointer rounded-2xl border border-[#262626] bg-[#141414] p-5 transition-colors hover:border-[#3F3F46] flex flex-col justify-between select-none"
          >
            {/* Card top metadata */}
            <div className="flex items-center justify-between gap-2">
              <div className="flex items-center gap-1.5 min-w-0">
                <span className="rounded-md border border-[#262626] bg-[#1C1C1E] px-2 py-0.5 font-mono text-[11px] font-medium text-[#E4E4E7]">
                  {currentCard.level}
                </span>
                <span
                  className={`truncate rounded-md border px-2 py-0.5 text-[11px] font-medium ${
                    currentCard.isCustom
                      ? 'border-[#F59E0B]/30 bg-[#F59E0B]/10 text-[#FCD34D]'
                      : 'border-[#262626] bg-[#1C1C1E] text-[#A1A1AA]'
                  }`}
                >
                  {VOCAB_CATEGORY_LABELS[currentCard.category] ?? currentCard.category}
                </span>
              </div>

              <div className="flex shrink-0 items-center gap-2">
                {currentRecord ? (
                  <div className="flex items-center gap-1.5">
                    <div className="inline-flex items-center gap-1" aria-label={`Шаг ${currentStage}/4`}>
                      {[0, 1, 2, 3].map((dot) => (
                        <span
                          key={dot}
                          className={`h-1.5 w-1.5 rounded-full ${
                            dot < currentStage ? 'bg-[#22C55E]' : 'bg-[#262626]'
                          }`}
                        />
                      ))}
                    </div>
                    <span className="font-mono text-[10px] text-[#A1A1AA]">
                      {currentStage}/4
                    </span>
                  </div>
                ) : (
                  <span className="inline-flex items-center gap-1 rounded-full border border-[#262626] bg-[#1C1C1E] px-2 py-0.5 text-[10px] font-medium text-[#E4E4E7]">
                    <Sparkles className="h-2.5 w-2.5" />
                    Новое
                  </span>
                )}

                {currentCard.isCustom && (
                  <button
                    type="button"
                    aria-label="Удалить из моих слов"
                    onClick={(e) => {
                      e.stopPropagation();
                      removeVocabItem(currentCard.id);
                    }}
                    className="rounded-md p-1 text-[#71717A] hover:bg-[#1C1C1E] hover:text-[#EF4444]"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                )}
              </div>
            </div>

            {/* Card body */}
            <div className="py-6 text-center space-y-4">
              <div className="text-2xl font-semibold tracking-tight text-white leading-snug break-words">
                {currentCard.term}
              </div>

              {flipped && (
                <div className="space-y-3 border-t border-[#262626] pt-4 text-left">
                  <div className="text-center text-lg font-medium text-[#E4E4E7] leading-snug">
                    {currentCard.translation}
                  </div>
                  <div className="rounded-lg border border-[#262626] bg-[#1C1C1E] p-3 text-sm text-[#A1A1AA] leading-relaxed">
                    {currentCard.example}
                  </div>
                </div>
              )}
            </div>

            {/* Card footer hint */}
            <div className="text-center text-[11px] text-[#71717A]">
              {flipped
                ? 'Оцените, насколько легко вспомнили'
                : 'Нажмите на карточку, чтобы увидеть перевод'}
            </div>
          </div>

          {flipped && (
            <div className="grid grid-cols-3 gap-2">
              <button
                type="button"
                onClick={() => handleRate('again')}
                className="flex flex-col items-center justify-center gap-0.5 rounded-xl border border-[#EF4444]/30 bg-[#EF4444]/10 py-3 text-xs font-semibold text-[#FCA5A5] hover:bg-[#EF4444]/15"
              >
                <span className="inline-flex items-center gap-1">
                  <RotateCcw className="h-3.5 w-3.5" />
                  Снова
                </span>
                <span className="font-mono text-[10px] opacity-80">сейчас</span>
              </button>

              <button
                type="button"
                onClick={() => handleRate('good')}
                className="flex flex-col items-center justify-center gap-0.5 rounded-xl border border-[#F59E0B]/30 bg-[#F59E0B]/10 py-3 text-xs font-semibold text-[#FCD34D] hover:bg-[#F59E0B]/15"
              >
                <span>Норм</span>
                <span className="font-mono text-[10px] opacity-80">
                  {getNextSrsIntervalLabel(currentStage)}
                </span>
              </button>

              <button
                type="button"
                onClick={() => handleRate('easy')}
                className="flex flex-col items-center justify-center gap-0.5 rounded-xl border border-[#22C55E]/35 bg-[#22C55E]/15 py-3 text-xs font-semibold text-[#86EFAC] hover:bg-[#22C55E]/20"
              >
                <span>Знаю</span>
                <span className="font-mono text-[10px] opacity-85">
                  {getVocabEasyIntervalLabel(currentStage)}
                </span>
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
