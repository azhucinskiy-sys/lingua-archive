import { CheckCircle2, Eye, RotateCcw, X } from 'lucide-react';
import { useState } from 'react';
import { getNextSrsIntervalLabel, useAppStore } from '../../store/useAppStore';
import type { ErrorLogItem } from '../../types';

interface ReviewSessionProps {
  items: ErrorLogItem[];
  onFinish: () => void;
}

export function ReviewSession({ items, onFinish }: ReviewSessionProps) {
  const { reviewError } = useAppStore();
  const [index, setIndex] = useState(0);
  const [revealed, setRevealed] = useState(false);
  const [reviewedCount, setReviewedCount] = useState(0);

  if (items.length === 0 || index >= items.length) {
    return (
      <section className="rounded-xl border border-[#262626] bg-[#141414] p-6 text-center space-y-4">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full border border-[#22C55E]/30 bg-[#22C55E]/10 text-[#22C55E]">
          <CheckCircle2 className="h-6 w-6" />
        </div>
        <div className="space-y-1">
          <h2 className="text-base font-semibold text-white">Повторение завершено</h2>
          <p className="text-xs text-[#A1A1AA]">
            Обработано карточек: <span className="font-mono text-white">{reviewedCount}</span>.
            Следующие интервалы обновлены.
          </p>
        </div>
        <button
          type="button"
          onClick={onFinish}
          className="w-full rounded-lg bg-[#E4E4E7] py-3 text-sm font-semibold text-[#0A0A0A] hover:bg-white"
        >
          Вернуться в Ошибки
        </button>
      </section>
    );
  }

  const current = items[index];
  const nextLabel = getNextSrsIntervalLabel(current.stage);

  const handleGrade = (remembered: boolean) => {
    reviewError(current.id, remembered);
    setReviewedCount((prev) => prev + 1);
    setRevealed(false);
    setIndex((prev) => prev + 1);
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between text-xs text-[#A1A1AA]">
        <span className="font-medium text-white">
          SRS Review ·{' '}
          <span className="font-mono text-[#A1A1AA]">
            {index + 1}/{items.length}
          </span>
        </span>
        <button
          type="button"
          onClick={onFinish}
          aria-label="Закрыть повторение"
          className="flex h-7 w-7 items-center justify-center rounded-md border border-[#262626] bg-[#141414] text-[#A1A1AA] hover:text-white"
        >
          <X className="h-3.5 w-3.5" />
        </button>
      </div>

      <div className="h-1 w-full overflow-hidden rounded-full bg-[#1C1C1E]">
        <div
          className="h-full rounded-full bg-[#E4E4E7] transition-all duration-300"
          style={{ width: `${(index / Math.max(1, items.length)) * 100}%` }}
        />
      </div>

      <article className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-4">
        <div className="flex items-center justify-between gap-2">
          <span className="rounded-md border border-[#262626] bg-[#1C1C1E] px-2 py-0.5 text-[11px] font-medium text-[#E4E4E7]">
            {current.category}
          </span>
          <div className="flex items-center gap-2">
            <div className="inline-flex items-center gap-1" aria-label={`Шаг ${current.stage}/4`}>
              {[0, 1, 2, 3].map((dot) => (
                <span
                  key={dot}
                  className={`h-1.5 w-1.5 rounded-full ${
                    dot < current.stage ? 'bg-[#22C55E]' : 'bg-[#262626]'
                  }`}
                />
              ))}
            </div>
            <span className="font-mono text-[11px] text-[#A1A1AA]">
              Шаг {current.stage}/4
            </span>
          </div>
        </div>

        {current.prompt && (
          <div className="rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-3 text-sm text-white leading-relaxed">
            {current.prompt}
          </div>
        )}

        <div className="space-y-1.5">
          <div className="text-[11px] font-semibold uppercase tracking-wider text-[#A1A1AA]">
            Твоя прошлая ошибка
          </div>
          <div className="flex items-start gap-2 rounded-lg border border-[#EF4444]/25 bg-[#EF4444]/10 px-3 py-2 text-sm text-[#FCA5A5]">
            <span className="shrink-0 font-mono text-[#EF4444]">✗</span>
            <span className="font-mono">{current.userAnswer}</span>
          </div>
        </div>

        {revealed && (
          <div className="space-y-2 border-t border-[#262626] pt-3">
            <div className="text-[11px] font-semibold uppercase tracking-wider text-[#A1A1AA]">
              Правильный вариант
            </div>
            <div className="flex items-start gap-2 rounded-lg border border-[#22C55E]/25 bg-[#22C55E]/10 px-3 py-2 text-sm text-[#86EFAC]">
              <span className="shrink-0 font-mono text-[#22C55E]">✓</span>
              <span className="font-mono">{current.correctAnswer}</span>
            </div>
            <p className="text-xs text-[#A1A1AA] leading-relaxed">{current.explanation}</p>
          </div>
        )}
      </article>

      {!revealed ? (
        <button
          type="button"
          onClick={() => setRevealed(true)}
          className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#E4E4E7] py-3.5 text-sm font-semibold text-[#0A0A0A] hover:bg-white"
        >
          <Eye className="h-4 w-4" />
          Показать ответ
        </button>
      ) : (
        <div className="grid grid-cols-2 gap-2">
          <button
            type="button"
            onClick={() => handleGrade(false)}
            className="flex flex-col items-center justify-center gap-0.5 rounded-xl border border-[#F59E0B]/30 bg-[#F59E0B]/10 py-3 text-xs font-semibold text-[#FCD34D] hover:bg-[#F59E0B]/15"
          >
            <span className="inline-flex items-center gap-1">
              <RotateCcw className="h-3.5 w-3.5" />
              Повторить
            </span>
            <span className="font-mono text-[10px] opacity-80">сейчас</span>
          </button>

          <button
            type="button"
            onClick={() => handleGrade(true)}
            className="flex flex-col items-center justify-center gap-0.5 rounded-xl bg-[#E4E4E7] py-3 text-xs font-semibold text-[#0A0A0A] hover:bg-white"
          >
            <span>Помню</span>
            <span className="font-mono text-[10px] opacity-70">{nextLabel}</span>
          </button>
        </div>
      )}
    </div>
  );
}
