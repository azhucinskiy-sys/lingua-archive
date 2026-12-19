import { Check, Play, RotateCcw, Trash2 } from 'lucide-react';
import { useMemo, useState } from 'react';
import { isErrorDue, useAppStore } from '../../store/useAppStore';
import type { ErrorLogItem } from '../../types';

type ErrorFilter = 'due' | 'all' | 'mastered';

const SOURCE_LABELS: Record<ErrorLogItem['source'], string> = {
  exams: 'Exams',
  writing: 'Writing',
  speaking: 'Speaking',
};

function formatSrsBadge(item: ErrorLogItem, nowMs: number): { label: string; className: string } {
  if (item.mastered) {
    return {
      label: 'Mastered',
      className: 'border-[#22C55E]/30 bg-[#22C55E]/10 text-[#86EFAC]',
    };
  }
  const diffMs = new Date(item.nextReviewAt).getTime() - nowMs;
  if (diffMs <= 0) {
    return {
      label: 'Due now',
      className: 'border-[#F59E0B]/30 bg-[#F59E0B]/10 text-[#FCD34D]',
    };
  }
  const days = Math.max(1, Math.ceil(diffMs / 86_400_000));
  return {
    label: `In ${days}d`,
    className: 'border-[#262626] bg-[#1C1C1E] text-[#A1A1AA]',
  };
}

export function ErrorLog({ onStartReview }: { onStartReview: () => void }) {
  const { language, errors, toggleMastered, removeError } = useAppStore();
  const [filter, setFilter] = useState<ErrorFilter>('due');
  const nowMs = Date.now();

  const langErrors = useMemo(
    () => errors.filter((item) => item.language === language),
    [errors, language]
  );

  const dueCount = useMemo(
    () => langErrors.filter((item) => isErrorDue(item, nowMs)).length,
    [langErrors, nowMs]
  );
  const masteredCount = useMemo(
    () => langErrors.filter((item) => item.mastered).length,
    [langErrors]
  );

  const visibleItems = useMemo(() => {
    if (filter === 'due') return langErrors.filter((item) => isErrorDue(item, nowMs));
    if (filter === 'mastered') return langErrors.filter((item) => item.mastered);
    return langErrors;
  }, [langErrors, filter, nowMs]);

  return (
    <div className="space-y-4">
      <section className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-3">
        <div className="flex items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-white">Error Log · {language}</h2>
            <p className="text-xs text-[#A1A1AA]">
              Интервалы повторения: 1 / 3 / 7 / 14 дней
            </p>
          </div>
          <div className="rounded-lg border border-[#F59E0B]/30 bg-[#F59E0B]/10 px-2.5 py-1 text-center">
            <div className="font-mono text-sm font-bold text-[#FCD34D] leading-none">
              {dueCount}
            </div>
            <div className="mt-0.5 text-[10px] text-[#FCD34D]/80">due</div>
          </div>
        </div>

        <button
          type="button"
          disabled={dueCount === 0}
          onClick={onStartReview}
          className="flex w-full items-center justify-center gap-2 rounded-lg bg-[#E4E4E7] py-3 text-sm font-semibold text-[#0A0A0A] transition-colors hover:bg-white disabled:opacity-40"
        >
          <Play className="h-4 w-4 fill-current" />
          Review Due ({dueCount})
        </button>
      </section>

      <div className="flex items-center gap-2">
        {(
          [
            { id: 'due', label: 'Due', count: dueCount },
            { id: 'all', label: 'All', count: langErrors.length },
            { id: 'mastered', label: 'Mastered', count: masteredCount },
          ] as const
        ).map((pill) => {
          const active = filter === pill.id;
          return (
            <button
              key={pill.id}
              type="button"
              onClick={() => setFilter(pill.id)}
              className={`rounded-full px-3.5 py-1.5 text-xs transition-colors ${
                active
                  ? 'bg-[#E4E4E7] font-semibold text-[#0A0A0A]'
                  : 'border border-[#262626] bg-[#141414] font-medium text-[#A1A1AA] hover:text-white'
              }`}
            >
              {pill.label}{' '}
              <span
                className={`font-mono text-[11px] ${
                  active ? 'text-[#0A0A0A]/70' : 'text-[#71717A]'
                }`}
              >
                ({pill.count})
              </span>
            </button>
          );
        })}
      </div>

      {visibleItems.length === 0 ? (
        <div className="rounded-xl border border-dashed border-[#262626] bg-[#141414]/60 px-5 py-8 text-center space-y-1.5">
          <p className="text-sm font-medium text-white">
            {filter === 'due'
              ? 'Нет ошибок к повторению'
              : filter === 'mastered'
                ? 'Пока нет освоенных карточек'
                : 'Журнал ошибок пуст'}
          </p>
          <p className="text-xs text-[#A1A1AA]">
            Все ошибки из Exams (а позже из Writing и Speaking) попадают сюда автоматически.
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {visibleItems.map((item) => {
            const badge = formatSrsBadge(item, nowMs);
            return (
              <article
                key={item.id}
                className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-2.5"
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="min-w-0">
                    <div className="text-sm font-semibold text-white truncate">
                      {item.category}
                    </div>
                    <div className="text-[11px] text-[#71717A]">
                      {SOURCE_LABELS[item.source]} ·{' '}
                      {new Date(item.createdAt).toLocaleDateString('ru-RU')}
                    </div>
                  </div>
                  <span
                    className={`shrink-0 rounded-md border px-2 py-0.5 font-mono text-[10px] font-medium ${badge.className}`}
                  >
                    {badge.label}
                  </span>
                </div>

                {item.prompt && (
                  <p className="text-xs text-[#A1A1AA] leading-snug">{item.prompt}</p>
                )}

                <div className="space-y-1.5 text-xs">
                  <div className="flex items-start gap-2 rounded-lg border border-[#EF4444]/25 bg-[#EF4444]/10 px-3 py-2 text-[#FCA5A5]">
                    <span className="shrink-0 font-mono text-[#EF4444]">✗</span>
                    <span className="font-mono">{item.userAnswer}</span>
                  </div>
                  <div className="flex items-start gap-2 rounded-lg border border-[#22C55E]/25 bg-[#22C55E]/10 px-3 py-2 text-[#86EFAC]">
                    <span className="shrink-0 font-mono text-[#22C55E]">✓</span>
                    <span className="font-mono">{item.correctAnswer}</span>
                  </div>
                </div>

                <p className="text-xs text-[#A1A1AA] leading-relaxed">{item.explanation}</p>

                <div className="flex items-center gap-2 pt-1">
                  <button
                    type="button"
                    onClick={() => toggleMastered(item.id)}
                    className={`inline-flex flex-1 items-center justify-center gap-1.5 rounded-lg border py-2 text-xs font-medium transition-colors ${
                      item.mastered
                        ? 'border-[#262626] bg-[#1C1C1E] text-[#E4E4E7] hover:border-[#3F3F46]'
                        : 'border-[#22C55E]/30 bg-[#22C55E]/10 text-[#86EFAC] hover:bg-[#22C55E]/15'
                    }`}
                  >
                    {item.mastered ? (
                      <>
                        <RotateCcw className="h-3.5 w-3.5" />
                        Return
                      </>
                    ) : (
                      <>
                        <Check className="h-3.5 w-3.5" />
                        Mastered
                      </>
                    )}
                  </button>
                  <button
                    type="button"
                    onClick={() => removeError(item.id)}
                    aria-label="Удалить ошибку"
                    className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-[#262626] bg-[#1C1C1E] text-[#71717A] transition-colors hover:border-[#EF4444]/40 hover:text-[#EF4444]"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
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
