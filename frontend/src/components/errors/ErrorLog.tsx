import { Check, Play, RotateCcw, Trash2 } from 'lucide-react';
import { useMemo, useState } from 'react';
import { formatTimeUntilReview, isErrorDue, useAppStore } from '../../store/useAppStore';
import type { ErrorLogItem } from '../../types';

type ErrorViewTab = 'queue' | 'mastered';

const SOURCE_LABELS: Record<ErrorLogItem['source'], string> = {
  exams: 'Exams',
  writing: 'Writing',
  speaking: 'Speaking',
};

function MasteryDots({ stage }: { stage: ErrorLogItem['stage'] }) {
  return (
    <div className="inline-flex items-center gap-1" aria-label={`Шаг ${stage}/4`}>
      {[0, 1, 2, 3].map((dot) => (
        <span
          key={dot}
          className={`h-1.5 w-1.5 rounded-full ${
            dot < stage ? 'bg-[#22C55E]' : 'bg-[#262626]'
          }`}
        />
      ))}
    </div>
  );
}

function formatSrsBadge(item: ErrorLogItem, nowMs: number): { label: string; className: string } {
  if (item.mastered) {
    return {
      label: 'Освоено',
      className: 'border-[#22C55E]/30 bg-[#22C55E]/10 text-[#86EFAC]',
    };
  }
  if (item.nextReviewAt <= nowMs) {
    return {
      label: 'сейчас',
      className: 'border-[#F59E0B]/30 bg-[#F59E0B]/10 text-[#FCD34D]',
    };
  }
  return {
    label: formatTimeUntilReview(item.nextReviewAt, nowMs),
    className: 'border-[#262626] bg-[#1C1C1E] text-[#A1A1AA]',
  };
}

interface ErrorCardProps {
  item: ErrorLogItem;
  nowMs: number;
  onToggleMastered: (id: string) => void;
  onRemove: (id: string) => void;
}

function ErrorCard({ item, nowMs, onToggleMastered, onRemove }: ErrorCardProps) {
  const badge = formatSrsBadge(item, nowMs);
  return (
    <article className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-2.5">
      <div className="flex items-start justify-between gap-2">
        <div className="min-w-0">
          <div className="text-sm font-semibold text-white truncate">{item.category}</div>
          <div className="mt-0.5 flex items-center gap-2 text-[11px] text-[#71717A]">
            <span>
              {SOURCE_LABELS[item.source]} ·{' '}
              {new Date(item.createdAt).toLocaleDateString('ru-RU')}
            </span>
            {!item.mastered && (
              <span className="inline-flex items-center gap-1.5">
                <MasteryDots stage={item.stage} />
                <span className="font-mono text-[10px] text-[#A1A1AA]">
                  {item.stage}/4
                </span>
              </span>
            )}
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
          onClick={() => onToggleMastered(item.id)}
          className={`inline-flex flex-1 items-center justify-center gap-1.5 rounded-lg border py-2 text-xs font-medium transition-colors ${
            item.mastered
              ? 'border-[#262626] bg-[#1C1C1E] text-[#E4E4E7] hover:border-[#3F3F46]'
              : 'border-[#22C55E]/30 bg-[#22C55E]/10 text-[#86EFAC] hover:bg-[#22C55E]/15'
          }`}
        >
          {item.mastered ? (
            <>
              <RotateCcw className="h-3.5 w-3.5" />
              Вернуть
            </>
          ) : (
            <>
              <Check className="h-3.5 w-3.5" />
              Освоено
            </>
          )}
        </button>
        <button
          type="button"
          onClick={() => onRemove(item.id)}
          aria-label="Удалить ошибку"
          className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border border-[#262626] bg-[#1C1C1E] text-[#71717A] transition-colors hover:border-[#EF4444]/40 hover:text-[#EF4444]"
        >
          <Trash2 className="h-3.5 w-3.5" />
        </button>
      </div>
    </article>
  );
}

export function ErrorLog({ onStartReview }: { onStartReview: () => void }) {
  const { language, errors, nowMs, toggleMastered, removeError } = useAppStore();
  const [viewTab, setViewTab] = useState<ErrorViewTab>('queue');

  const langErrors = useMemo(
    () => errors.filter((item) => item.language === language),
    [errors, language]
  );

  const dueItems = useMemo(
    () =>
      langErrors
        .filter((item) => isErrorDue(item, nowMs))
        .sort((a, b) => a.nextReviewAt - b.nextReviewAt),
    [langErrors, nowMs]
  );

  const upcomingItems = useMemo(
    () =>
      langErrors
        .filter((item) => !item.mastered && !isErrorDue(item, nowMs))
        .sort((a, b) => a.nextReviewAt - b.nextReviewAt),
    [langErrors, nowMs]
  );

  const masteredItems = useMemo(
    () => langErrors.filter((item) => item.mastered),
    [langErrors]
  );

  const activeCount = dueItems.length + upcomingItems.length;

  return (
    <div className="space-y-4">
      <section className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-3">
        <div className="flex items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-white">Ошибки · {language}</h2>
            <p className="text-xs text-[#A1A1AA]">
              SRS: 1 ч · 1 дн. · 3 дн. · 7 дн. → Освоено
            </p>
          </div>
          <div className="rounded-lg border border-[#F59E0B]/30 bg-[#F59E0B]/10 px-2.5 py-1 text-center">
            <div className="font-mono text-sm font-bold text-[#FCD34D] leading-none">
              {dueItems.length}
            </div>
            <div className="mt-0.5 text-[10px] text-[#FCD34D]/80">сейчас</div>
          </div>
        </div>

        <button
          type="button"
          disabled={dueItems.length === 0}
          onClick={onStartReview}
          className="flex w-full items-center justify-center gap-2 rounded-lg bg-[#E4E4E7] py-3 text-sm font-semibold text-[#0A0A0A] transition-colors hover:bg-white disabled:opacity-40"
        >
          <Play className="h-4 w-4 fill-current" />
          Повторить сейчас ({dueItems.length})
        </button>
      </section>

      <div className="flex items-center gap-2">
        {(
          [
            { id: 'queue', label: 'Очередь', count: activeCount },
            { id: 'mastered', label: 'Освоено', count: masteredItems.length },
          ] as const
        ).map((pill) => {
          const active = viewTab === pill.id;
          return (
            <button
              key={pill.id}
              type="button"
              onClick={() => setViewTab(pill.id)}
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

      {viewTab === 'mastered' ? (
        masteredItems.length === 0 ? (
          <div className="rounded-xl border border-dashed border-[#262626] bg-[#141414]/60 px-5 py-8 text-center space-y-1.5">
            <p className="text-sm font-medium text-white">Пока нет освоенных карточек</p>
            <p className="text-xs text-[#A1A1AA]">
              Пройди 4 шага SRS без ошибок или отметь карточку вручную.
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {masteredItems.map((item) => (
              <ErrorCard
                key={item.id}
                item={item}
                nowMs={nowMs}
                onToggleMastered={toggleMastered}
                onRemove={removeError}
              />
            ))}
          </div>
        )
      ) : (
        <div className="space-y-5">
          <section className="space-y-2.5">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-[#FCD34D]">
                Повторить сейчас
              </h3>
              <span className="rounded-md border border-[#F59E0B]/30 bg-[#F59E0B]/10 px-2 py-0.5 font-mono text-[11px] font-semibold text-[#FCD34D]">
                {dueItems.length}
              </span>
            </div>
            {dueItems.length === 0 ? (
              <div className="rounded-xl border border-dashed border-[#262626] bg-[#141414]/60 px-4 py-5 text-center space-y-1">
                <p className="text-xs font-medium text-white">Сейчас всё повторено</p>
                <p className="text-[11px] text-[#71717A]">
                  Новые ошибки из Exams, Writing и Speaking появятся здесь сразу.
                </p>
              </div>
            ) : (
              <div className="space-y-3">
                {dueItems.map((item) => (
                  <ErrorCard
                    key={item.id}
                    item={item}
                    nowMs={nowMs}
                    onToggleMastered={toggleMastered}
                    onRemove={removeError}
                  />
                ))}
              </div>
            )}
          </section>

          <section className="space-y-2.5">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-[#A1A1AA]">
                На очереди
              </h3>
              <span className="rounded-md border border-[#262626] bg-[#1C1C1E] px-2 py-0.5 font-mono text-[11px] font-semibold text-[#A1A1AA]">
                {upcomingItems.length}
              </span>
            </div>
            {upcomingItems.length === 0 ? (
              <div className="rounded-xl border border-dashed border-[#262626] bg-[#141414]/60 px-4 py-5 text-center">
                <p className="text-xs text-[#71717A]">Нет карточек, ожидающих интервала.</p>
              </div>
            ) : (
              <div className="space-y-3">
                {upcomingItems.map((item) => (
                  <ErrorCard
                    key={item.id}
                    item={item}
                    nowMs={nowMs}
                    onToggleMastered={toggleMastered}
                    onRemove={removeError}
                  />
                ))}
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
