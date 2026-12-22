import { AlertTriangle, CheckCircle2, Clock, RotateCcw, XCircle } from 'lucide-react';
import { useAppStore } from '../../store/useAppStore';
import type { ExamMode, QuizAnswerRecord } from '../../types';

interface ExamResultsProps {
  trackName: string;
  mode: ExamMode;
  records: QuizAnswerRecord[];
  elapsedSeconds: number;
  backLabel?: string;
  onRetry: () => void;
  onBack: () => void;
}

export function ExamResults({
  trackName,
  mode,
  records,
  elapsedSeconds,
  backLabel = 'К трекам',
  onRetry,
  onBack,
}: ExamResultsProps) {
  const { setActiveTab } = useAppStore();
  const total = records.length;
  const correct = records.filter((r) => r.isCorrect).length;
  const wrongCount = total - correct;
  const percent = total > 0 ? Math.round((correct / total) * 100) : 0;

  const accentClass =
    percent >= 75
      ? 'text-[#22C55E] border-[#22C55E]/30 bg-[#22C55E]/10'
      : percent >= 50
        ? 'text-[#F59E0B] border-[#F59E0B]/30 bg-[#F59E0B]/10'
        : 'text-[#EF4444] border-[#EF4444]/30 bg-[#EF4444]/10';

  const mins = Math.floor(elapsedSeconds / 60);
  const secs = elapsedSeconds % 60;

  return (
    <div className="space-y-4">
      <section className="rounded-xl border border-[#262626] bg-[#141414] p-5 text-center space-y-4">
        <div className="space-y-1">
          <p className="text-xs font-medium text-[#A1A1AA]">
            {trackName} · {mode === 'quick' ? 'Quick 5 min' : 'Simulation'}
          </p>
          <div
            className={`mx-auto flex h-24 w-24 flex-col items-center justify-center rounded-full border-2 ${accentClass}`}
          >
            <span className="font-mono text-2xl font-bold">{percent}%</span>
            <span className="font-mono text-[11px] opacity-80">
              {correct}/{total}
            </span>
          </div>
        </div>

        <div className="flex items-center justify-center gap-4 text-xs text-[#A1A1AA]">
          <span className="inline-flex items-center gap-1 font-mono">
            <Clock className="h-3.5 w-3.5" />
            {String(mins).padStart(2, '0')}:{String(secs).padStart(2, '0')}
          </span>
          <span>
            Ошибок: <span className="font-mono text-white">{wrongCount}</span>
          </span>
        </div>

        {wrongCount > 0 && (
          <div className="flex items-center justify-center gap-2 rounded-lg border border-[#EF4444]/25 bg-[#EF4444]/10 px-3 py-2 text-xs text-[#FCA5A5]">
            <AlertTriangle className="h-3.5 w-3.5 shrink-0 text-[#EF4444]" />
            <span>
              {wrongCount}{' '}
              {wrongCount === 1 ? 'ошибка сохранена' : 'ошибки сохранены'} в журнал Errors
            </span>
          </div>
        )}

        <div className="grid grid-cols-2 gap-2 pt-1">
          <button
            type="button"
            onClick={onRetry}
            className="flex items-center justify-center gap-1.5 rounded-lg border border-[#262626] bg-[#1C1C1E] py-2.5 text-xs font-semibold text-white hover:border-[#3F3F46]"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Еще раз
          </button>
          {wrongCount > 0 ? (
            <button
              type="button"
              onClick={() => setActiveTab('errors')}
              className="rounded-lg bg-[#E4E4E7] py-2.5 text-xs font-semibold text-[#0A0A0A] hover:bg-white"
            >
              Разобрать Errors
            </button>
          ) : (
            <button
              type="button"
              onClick={onBack}
              className="rounded-lg bg-[#E4E4E7] py-2.5 text-xs font-semibold text-[#0A0A0A] hover:bg-white"
            >
              {backLabel}
            </button>
          )}
        </div>
      </section>

      <section className="space-y-2.5">
        <div className="flex items-center justify-between px-0.5">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[#A1A1AA]">
            Разбор ответов
          </h3>
          <button
            type="button"
            onClick={onBack}
            className="text-xs text-[#A1A1AA] underline underline-offset-4 hover:text-white"
          >
            {backLabel}
          </button>
        </div>

        {records.map((rec, idx) => (
          <article
            key={rec.question.id}
            className="rounded-xl border border-[#262626] bg-[#141414] p-3.5 space-y-2"
          >
            <div className="flex items-start justify-between gap-2">
              <div className="flex items-center gap-1.5 text-xs font-medium text-[#A1A1AA]">
                {rec.isCorrect ? (
                  <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-[#22C55E]" />
                ) : (
                  <XCircle className="h-3.5 w-3.5 shrink-0 text-[#EF4444]" />
                )}
                <span>
                  #{idx + 1} · {rec.question.category} ({rec.question.level})
                </span>
              </div>
            </div>

            <p className="text-xs text-white leading-snug">
              {rec.question.sentence ?? rec.question.prompt}
            </p>

            <div className="space-y-1 text-xs">
              {!rec.isCorrect && (
                <div className="rounded-md border border-[#EF4444]/25 bg-[#EF4444]/10 px-2.5 py-1.5 font-mono text-[#FCA5A5]">
                  ✗ {rec.userAnswer || '(пропущено)'}
                </div>
              )}
              <div className="rounded-md border border-[#22C55E]/25 bg-[#22C55E]/10 px-2.5 py-1.5 font-mono text-[#86EFAC]">
                ✓ {rec.question.correctAnswer}
              </div>
            </div>

            <p className="text-[11px] text-[#A1A1AA] leading-snug">
              {rec.question.explanation}
            </p>
          </article>
        ))}
      </section>
    </div>
  );
}
