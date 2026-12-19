import { AlertTriangle, Loader2, Pause, Play, RotateCcw, Sparkles } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import { WRITING_TASKS_BY_LANGUAGE } from '../../data/practice/tasks';
import { evaluateWriting } from '../../services/api';
import { useAppStore } from '../../store/useAppStore';
import type { WritingFeedback } from '../../types';

function countWords(text: string): number {
  const trimmed = text.trim();
  if (!trimmed) return 0;
  return trimmed.split(/\s+/).length;
}

function formatClock(totalSeconds: number): string {
  const safe = Math.max(0, totalSeconds);
  const mins = Math.floor(safe / 60);
  const secs = safe % 60;
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

export function WritingTab() {
  const { language, addError } = useAppStore();
  const tasks = WRITING_TASKS_BY_LANGUAGE[language];
  const [selectedId, setSelectedId] = useState(tasks[0].id);
  const [text, setText] = useState('');
  const [secondsLeft, setSecondsLeft] = useState(tasks[0].durationMinutes * 60);
  const [timerRunning, setTimerRunning] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [feedback, setFeedback] = useState<WritingFeedback | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    setSelectedId(tasks[0].id);
    setText('');
    setSecondsLeft(tasks[0].durationMinutes * 60);
    setTimerRunning(false);
    setFeedback(null);
    setErrorMsg(null);
  }, [language, tasks]);

  const activeTask = useMemo(
    () => tasks.find((t) => t.id === selectedId) ?? tasks[0],
    [tasks, selectedId]
  );

  useEffect(() => {
    if (!timerRunning) return;
    const id = window.setInterval(() => {
      setSecondsLeft((prev) => {
        if (prev <= 1) {
          setTimerRunning(false);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => window.clearInterval(id);
  }, [timerRunning]);

  const wordCount = countWords(text);
  const wordGoalMet = wordCount >= activeTask.minWords;

  const handleSelectTask = (taskId: string) => {
    const next = tasks.find((t) => t.id === taskId) ?? tasks[0];
    setSelectedId(next.id);
    setSecondsLeft(next.durationMinutes * 60);
    setTimerRunning(false);
    setFeedback(null);
    setErrorMsg(null);
  };

  const handleSubmit = async () => {
    if (text.trim().length < 10) {
      setErrorMsg('Введите минимум 10 символов для разбора.');
      return;
    }
    setIsSubmitting(true);
    setErrorMsg(null);
    try {
      const result = await evaluateWriting({
        language,
        taskId: activeTask.id,
        taskTitle: `${activeTask.exam} · ${activeTask.title}`,
        taskPrompt: activeTask.prompt,
        text: text.trim(),
      });
      setFeedback(result);
      setTimerRunning(false);

      for (const err of result.grammarErrors) {
        addError({
          language,
          source: 'writing',
          category: err.category || activeTask.exam,
          prompt: activeTask.title,
          userAnswer: err.wrong,
          correctAnswer: err.right,
          explanation: err.explanation,
        });
      }
    } catch (err) {
      setErrorMsg(
        err instanceof Error
          ? err.message
          : 'Бэкенд или Ollama недоступны. Запустите FastAPI и Ollama локально.'
      );
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="no-scrollbar flex items-center gap-2 overflow-x-auto pb-0.5">
        {tasks.map((task) => {
          const active = task.id === activeTask.id;
          return (
            <button
              key={task.id}
              type="button"
              onClick={() => handleSelectTask(task.id)}
              className={`shrink-0 rounded-full px-3.5 py-1.5 text-xs transition-colors ${
                active
                  ? 'bg-[#E4E4E7] font-semibold text-[#0A0A0A]'
                  : 'border border-[#262626] bg-[#141414] font-medium text-[#A1A1AA] hover:text-white'
              }`}
            >
              {task.exam}
            </button>
          );
        })}
      </div>

      <article className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-3">
        <div className="flex items-start justify-between gap-2">
          <div>
            <h3 className="text-sm font-semibold text-white">{activeTask.title}</h3>
            <p className="text-[11px] text-[#A1A1AA]">
              {activeTask.exam} · цель от {activeTask.minWords} слов
            </p>
          </div>
          <span className="rounded-md border border-[#262626] bg-[#1C1C1E] px-2 py-0.5 font-mono text-[11px] text-[#E4E4E7]">
            {activeTask.level}
          </span>
        </div>

        <p className="text-xs text-[#E4E4E7] leading-relaxed">{activeTask.prompt}</p>

        <div className="flex items-center justify-between gap-2 border-t border-[#262626] pt-2.5 text-xs">
          <span className={`font-mono font-semibold ${secondsLeft < 60 ? 'text-[#F59E0B]' : 'text-[#E4E4E7]'}`}>
            {formatClock(secondsLeft)}
          </span>
          <div className="flex items-center gap-1.5">
            <button
              type="button"
              onClick={() => setTimerRunning((prev) => !prev)}
              className="inline-flex items-center gap-1 rounded-md border border-[#262626] bg-[#1C1C1E] px-2.5 py-1 text-[11px] text-[#E4E4E7] hover:border-[#3F3F46]"
            >
              {timerRunning ? <Pause className="h-3 w-3" /> : <Play className="h-3 w-3" />}
              {timerRunning ? 'Пауза' : 'Таймер'}
            </button>
            <button
              type="button"
              onClick={() => {
                setTimerRunning(false);
                setSecondsLeft(activeTask.durationMinutes * 60);
              }}
              aria-label="Сбросить таймер"
              className="flex h-6 w-6 items-center justify-center rounded-md border border-[#262626] bg-[#1C1C1E] text-[#A1A1AA] hover:text-white"
            >
              <RotateCcw className="h-3 w-3" />
            </button>
          </div>
        </div>
      </article>

      <div className="space-y-2">
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          rows={7}
          placeholder="Напишите ответ здесь..."
          className="w-full resize-y rounded-xl border border-[#262626] bg-[#1C1C1E] p-3.5 text-sm text-white placeholder:text-[#71717A] focus:border-[#52525B] focus:outline-none leading-relaxed"
        />
        <div className="flex items-center justify-between px-0.5 text-xs">
          <span className={wordGoalMet ? 'text-[#22C55E] font-mono' : 'text-[#A1A1AA] font-mono'}>
            {wordCount} / {activeTask.minWords} words
          </span>
          {text && (
            <button
              type="button"
              onClick={() => {
                setText('');
                setFeedback(null);
              }}
              className="text-[#71717A] hover:text-[#E4E4E7]"
            >
              Очистить
            </button>
          )}
        </div>
      </div>

      {errorMsg && (
        <div className="flex items-start gap-2 rounded-lg border border-[#EF4444]/30 bg-[#EF4444]/10 p-3 text-xs text-[#FCA5A5]">
          <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#EF4444]" />
          <span>{errorMsg}</span>
        </div>
      )}

      <button
        type="button"
        disabled={isSubmitting || text.trim().length < 10}
        onClick={handleSubmit}
        className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#E4E4E7] py-3.5 text-sm font-semibold text-[#0A0A0A] transition-colors hover:bg-white disabled:opacity-40"
      >
        {isSubmitting ? (
          <>
            <Loader2 className="h-4 w-4 animate-spin" />
            Проверка через Ollama...
          </>
        ) : (
          <>
            <Sparkles className="h-4 w-4" />
            Проверить с AI
          </>
        )}
      </button>

      {feedback && (
        <section className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-4">
          <div className="flex items-center justify-between gap-2">
            <div>
              <h3 className="text-sm font-semibold text-white">AI-разбор</h3>
              <p className="text-xs text-[#A1A1AA]">{feedback.scoreLabel}</p>
            </div>
            <span className="rounded-lg border border-[#22C55E]/30 bg-[#22C55E]/10 px-2.5 py-1 font-mono text-xs font-semibold text-[#86EFAC]">
              {feedback.estimatedLevel}
            </span>
          </div>

          <p className="text-xs text-[#E4E4E7] leading-relaxed">{feedback.summary}</p>

          {feedback.grammarErrors.length > 0 && (
            <div className="space-y-2">
              <div className="flex items-center justify-between text-[11px] uppercase tracking-wider text-[#A1A1AA]">
                <span className="font-semibold">Грамматика</span>
                <span className="text-[#86EFAC]">Сохранено в Errors</span>
              </div>
              {feedback.grammarErrors.map((err, idx) => (
                <div
                  key={`${err.wrong}-${idx}`}
                  className="space-y-1 rounded-lg border border-[#262626] bg-[#1C1C1E] p-2.5 text-xs"
                >
                  <div className="font-mono text-[#FCA5A5]">✗ {err.wrong}</div>
                  <div className="font-mono text-[#86EFAC]">✓ {err.right}</div>
                  <div className="text-[11px] text-[#A1A1AA]">{err.explanation}</div>
                </div>
              ))}
            </div>
          )}

          {feedback.vocabUpgrades.length > 0 && (
            <div className="space-y-2">
              <h4 className="text-[11px] font-semibold uppercase tracking-wider text-[#A1A1AA]">
                Усиление лексики (B2/C1)
              </h4>
              <div className="space-y-1.5">
                {feedback.vocabUpgrades.map((up, idx) => (
                  <div
                    key={`${up.weak}-${idx}`}
                    className="rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-2 text-xs space-y-0.5"
                  >
                    <div className="font-mono text-white">
                      <span className="text-[#A1A1AA]">{up.weak}</span> →{' '}
                      <span className="text-[#E4E4E7] font-semibold">{up.upgraded}</span>
                    </div>
                    {up.reason && (
                      <div className="text-[11px] text-[#A1A1AA]">{up.reason}</div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
