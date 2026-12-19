import { ArrowRight, Check, Lightbulb, RotateCcw, X } from 'lucide-react';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useAppStore } from '../../store/useAppStore';
import type { ExamMode, ExamQuestion, QuizAnswerRecord } from '../../types';

interface QuizRunnerProps {
  questions: ExamQuestion[];
  mode: ExamMode;
  trackName: string;
  durationSeconds: number;
  onComplete: (records: QuizAnswerRecord[], elapsedSeconds: number) => void;
  onExit: () => void;
}

const TYPE_LABELS: Record<ExamQuestion['type'], string> = {
  'multiple-choice': 'Multiple Choice',
  'fill-blank': 'Fill in the blank',
  'error-correction': 'Error Correction',
  'word-order': 'Word Order',
  translation: 'Translation',
};

function normalizeAnswer(value: string): string {
  return value
    .trim()
    .toLowerCase()
    .replace(/\s+/g, ' ')
    .replace(/[.!?]+$/g, '');
}

function isAnswerCorrect(question: ExamQuestion, rawAnswer: string): boolean {
  const normalized = normalizeAnswer(rawAnswer);
  if (!normalized) return false;
  const accepted = [question.correctAnswer, ...(question.acceptedAnswers ?? [])];
  return accepted.some((candidate) => normalizeAnswer(candidate) === normalized);
}

function formatTime(totalSeconds: number): string {
  const safe = Math.max(0, totalSeconds);
  const mins = Math.floor(safe / 60);
  const secs = safe % 60;
  return `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
}

export function QuizRunner({
  questions,
  mode,
  trackName,
  durationSeconds,
  onComplete,
  onExit,
}: QuizRunnerProps) {
  const { addError } = useAppStore();
  const [currentIndex, setCurrentIndex] = useState(0);
  const [remaining, setRemaining] = useState(durationSeconds);
  const [selectedOption, setSelectedOption] = useState('');
  const [textInput, setTextInput] = useState('');
  const [orderedIndices, setOrderedIndices] = useState<number[]>([]);
  const [showHint, setShowHint] = useState(false);
  const [checkedRecord, setCheckedRecord] = useState<QuizAnswerRecord | null>(null);
  const [records, setRecords] = useState<QuizAnswerRecord[]>([]);
  const recordedErrorIdsRef = useRef<Set<string>>(new Set());
  const finishedRef = useRef(false);

  const currentQuestion = questions[currentIndex];
  const isLast = currentIndex === questions.length - 1;

  const isChoiceQuestion =
    currentQuestion?.type === 'multiple-choice' ||
    (currentQuestion?.type === 'translation' && Boolean(currentQuestion.options?.length));

  const getCurrentAnswer = useCallback((): string => {
    if (!currentQuestion) return '';
    if (isChoiceQuestion) return selectedOption;
    if (currentQuestion.type === 'word-order') {
      const tokens = currentQuestion.tokens ?? [];
      return orderedIndices.map((idx) => tokens[idx]).join(' ');
    }
    return textInput.trim();
  }, [currentQuestion, isChoiceQuestion, orderedIndices, selectedOption, textInput]);

  const currentAnswer = getCurrentAnswer();
  const hasAnswer = currentAnswer.length > 0;

  const finalizeSession = useCallback(
    (finalRecords: QuizAnswerRecord[], timeLeft: number) => {
      if (finishedRef.current) return;
      finishedRef.current = true;

      for (const rec of finalRecords) {
        if (!rec.isCorrect && !recordedErrorIdsRef.current.has(rec.question.id)) {
          recordedErrorIdsRef.current.add(rec.question.id);
          addError({
            language: rec.question.language,
            source: 'exams',
            category: rec.question.category,
            prompt: rec.question.sentence ?? rec.question.prompt,
            userAnswer: rec.userAnswer || '(нет ответа)',
            correctAnswer: rec.question.correctAnswer,
            explanation: rec.question.explanation,
          });
        }
      }

      onComplete(finalRecords, Math.max(1, durationSeconds - timeLeft));
    },
    [addError, durationSeconds, onComplete]
  );

  // Use refs so timeout callback always sees latest state without resetting timer
  const recordsRef = useRef<QuizAnswerRecord[]>(records);
  recordsRef.current = records;
  const currentIndexRef = useRef(currentIndex);
  currentIndexRef.current = currentIndex;
  const checkedRecordRef = useRef<QuizAnswerRecord | null>(checkedRecord);
  checkedRecordRef.current = checkedRecord;

  useEffect(() => {
    const id = window.setInterval(() => {
      setRemaining((prev) => {
        if (prev <= 1) {
          window.clearInterval(id);
          const built = [...recordsRef.current];
          if (checkedRecordRef.current && built.length === currentIndexRef.current) {
            built.push(checkedRecordRef.current);
          }
          for (let i = built.length; i < questions.length; i += 1) {
            built.push({ question: questions[i], userAnswer: '', isCorrect: false });
          }
          finalizeSession(built, 0);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => window.clearInterval(id);
  }, [finalizeSession, questions]);

  const resetInputs = () => {
    setSelectedOption('');
    setTextInput('');
    setOrderedIndices([]);
    setShowHint(false);
    setCheckedRecord(null);
  };

  const handleCheckQuick = () => {
    if (!hasAnswer || checkedRecord) return;
    const isCorrect = isAnswerCorrect(currentQuestion, currentAnswer);
    const rec: QuizAnswerRecord = {
      question: currentQuestion,
      userAnswer: currentAnswer,
      isCorrect,
    };
    setCheckedRecord(rec);

    if (!isCorrect && !recordedErrorIdsRef.current.has(currentQuestion.id)) {
      recordedErrorIdsRef.current.add(currentQuestion.id);
      addError({
        language: currentQuestion.language,
        source: 'exams',
        category: currentQuestion.category,
        prompt: currentQuestion.sentence ?? currentQuestion.prompt,
        userAnswer: currentAnswer,
        correctAnswer: currentQuestion.correctAnswer,
        explanation: currentQuestion.explanation,
      });
    }
  };

  const handleAdvance = () => {
    const activeRecord: QuizAnswerRecord =
      checkedRecord ?? {
        question: currentQuestion,
        userAnswer: currentAnswer,
        isCorrect: isAnswerCorrect(currentQuestion, currentAnswer),
      };

    const nextRecords = [...records, activeRecord];
    if (isLast) {
      finalizeSession(nextRecords, remaining);
      return;
    }

    setRecords(nextRecords);
    setCurrentIndex((prev) => prev + 1);
    resetInputs();
  };

  const progressPct = useMemo(
    () => ((currentIndex + (checkedRecord ? 1 : 0)) / Math.max(1, questions.length)) * 100,
    [currentIndex, checkedRecord, questions.length]
  );

  const timerColor =
    remaining < 20
      ? 'text-[#EF4444]'
      : remaining < 60
        ? 'text-[#F59E0B]'
        : 'text-[#E4E4E7]';

  const wordTokens = currentQuestion.tokens ?? [];

  return (
    <div className="space-y-4">
      <div className="space-y-2">
        <div className="flex items-center justify-between gap-2 text-xs">
          <div className="flex items-center gap-2">
            <span className="font-medium text-white">{trackName}</span>
            <span className="font-mono text-[#71717A]">
              {currentIndex + 1}/{questions.length}
            </span>
          </div>

          <div className="flex items-center gap-2">
            <span className={`font-mono text-xs font-semibold ${timerColor}`}>
              {formatTime(remaining)}
            </span>
            <button
              type="button"
              onClick={onExit}
              aria-label="Выйти из теста"
              className="flex h-7 w-7 items-center justify-center rounded-md border border-[#262626] bg-[#141414] text-[#A1A1AA] hover:text-white"
            >
              <X className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>

        <div className="h-1 w-full overflow-hidden rounded-full bg-[#1C1C1E]">
          <div
            className="h-full rounded-full bg-[#E4E4E7] transition-all duration-300"
            style={{ width: `${progressPct}%` }}
          />
        </div>
      </div>

      <article className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-4">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-1.5">
            <span className="rounded-md border border-[#262626] bg-[#1C1C1E] px-2 py-0.5 font-mono text-[11px] text-[#E4E4E7]">
              {currentQuestion.level}
            </span>
            <span className="rounded-md border border-[#262626] bg-[#1C1C1E] px-2 py-0.5 text-[11px] text-[#A1A1AA]">
              {currentQuestion.category}
            </span>
          </div>
          <span className="text-[11px] text-[#71717A]">
            {TYPE_LABELS[currentQuestion.type]}
          </span>
        </div>

        <div className="space-y-2">
          <h2 className="text-sm font-medium text-[#A1A1AA] leading-snug">
            {currentQuestion.prompt}
          </h2>
          {currentQuestion.sentence && (
            <div className="rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-3 font-mono text-sm text-white leading-relaxed">
              {currentQuestion.sentence}
            </div>
          )}
        </div>

        {isChoiceQuestion && (
          <div className="space-y-2">
            {(currentQuestion.options ?? []).map((option) => {
              const isSelected = selectedOption === option;
              const isLocked = checkedRecord !== null;
              const isOptionCorrect =
                normalizeAnswer(option) === normalizeAnswer(currentQuestion.correctAnswer);

              let style =
                'border-[#262626] bg-[#1C1C1E] text-[#E4E4E7] hover:border-[#3F3F46]';
              if (isLocked) {
                if (isOptionCorrect) {
                  style = 'border-[#22C55E]/40 bg-[#22C55E]/15 text-[#86EFAC]';
                } else if (isSelected) {
                  style = 'border-[#EF4444]/40 bg-[#EF4444]/15 text-[#FCA5A5]';
                } else {
                  style = 'border-[#262626] bg-[#1C1C1E]/50 text-[#71717A]';
                }
              } else if (isSelected) {
                style = 'border-[#E4E4E7] bg-[#E4E4E7]/10 text-white';
              }

              return (
                <button
                  key={option}
                  type="button"
                  disabled={isLocked}
                  onClick={() => setSelectedOption(option)}
                  className={`flex w-full items-center justify-between gap-2 rounded-lg border px-3.5 py-3 text-left text-sm font-medium transition-colors ${style}`}
                >
                  <span>{option}</span>
                  {isLocked && isOptionCorrect && (
                    <Check className="h-4 w-4 shrink-0 text-[#22C55E]" />
                  )}
                  {isLocked && isSelected && !isOptionCorrect && (
                    <X className="h-4 w-4 shrink-0 text-[#EF4444]" />
                  )}
                </button>
              );
            })}
          </div>
        )}

        {(currentQuestion.type === 'fill-blank' ||
          currentQuestion.type === 'error-correction' ||
          (currentQuestion.type === 'translation' && !isChoiceQuestion)) && (
          <div className="space-y-2">
            <input
              type="text"
              value={textInput}
              disabled={checkedRecord !== null}
              onChange={(e) => setTextInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && hasAnswer) {
                  if (mode === 'quick' && !checkedRecord) handleCheckQuick();
                  else handleAdvance();
                }
              }}
              placeholder={
                currentQuestion.type === 'fill-blank'
                  ? 'Введите слово или форму...'
                  : currentQuestion.type === 'translation'
                    ? 'Введите перевод...'
                    : 'Введите исправленный вариант...'
              }
              autoCapitalize="none"
              autoCorrect="off"
              className="w-full rounded-lg border border-[#262626] bg-[#1C1C1E] px-3.5 py-3 font-mono text-sm text-white placeholder:text-[#71717A] focus:border-[#52525B] focus:outline-none disabled:opacity-70"
            />
          </div>
        )}

        {currentQuestion.type === 'word-order' && (
          <div className="space-y-3">
            <div className="min-h-14 rounded-lg border border-dashed border-[#3F3F46] bg-[#1C1C1E] p-2.5 flex flex-wrap gap-1.5 items-center">
              {orderedIndices.length === 0 ? (
                <span className="text-xs text-[#71717A]">
                  Нажимайте на слова ниже, чтобы собрать предложение
                </span>
              ) : (
                orderedIndices.map((tokenIdx) => (
                  <button
                    key={`selected-${tokenIdx}`}
                    type="button"
                    disabled={checkedRecord !== null}
                    onClick={() =>
                      setOrderedIndices((prev) => prev.filter((idx) => idx !== tokenIdx))
                    }
                    className="rounded-md bg-[#E4E4E7] px-2.5 py-1.5 text-xs font-semibold text-[#0A0A0A]"
                  >
                    {wordTokens[tokenIdx]}
                  </button>
                ))
              )}
            </div>

            <div className="flex flex-wrap gap-1.5">
              {wordTokens.map((token, idx) => {
                const used = orderedIndices.includes(idx);
                return (
                  <button
                    key={`pool-${idx}-${token}`}
                    type="button"
                    disabled={used || checkedRecord !== null}
                    onClick={() => setOrderedIndices((prev) => [...prev, idx])}
                    className={`rounded-md border px-2.5 py-1.5 text-xs font-medium transition-colors ${
                      used
                        ? 'border-[#262626] bg-[#141414] text-[#52525B]'
                        : 'border-[#262626] bg-[#1C1C1E] text-[#E4E4E7] hover:border-[#52525B]'
                    }`}
                  >
                    {token}
                  </button>
                );
              })}
            </div>

            {orderedIndices.length > 0 && !checkedRecord && (
              <button
                type="button"
                onClick={() => setOrderedIndices([])}
                className="inline-flex items-center gap-1 text-xs text-[#A1A1AA] hover:text-white"
              >
                <RotateCcw className="h-3 w-3" />
                Сбросить порядок
              </button>
            )}
          </div>
        )}

        {mode === 'quick' && currentQuestion.hint && !checkedRecord && (
          <div className="pt-1">
            {showHint ? (
              <div className="rounded-lg border border-[#F59E0B]/25 bg-[#F59E0B]/10 px-3 py-2 text-xs text-[#FCD34D]">
                {currentQuestion.hint}
              </div>
            ) : (
              <button
                type="button"
                onClick={() => setShowHint(true)}
                className="inline-flex items-center gap-1.5 text-xs text-[#A1A1AA] hover:text-white"
              >
                <Lightbulb className="h-3.5 w-3.5 text-[#F59E0B]" />
                Показать подсказку
              </button>
            )}
          </div>
        )}

        {checkedRecord && (
          <div
            className={`space-y-1.5 rounded-lg border p-3 text-xs ${
              checkedRecord.isCorrect
                ? 'border-[#22C55E]/30 bg-[#22C55E]/10 text-[#86EFAC]'
                : 'border-[#EF4444]/30 bg-[#EF4444]/10 text-[#FCA5A5]'
            }`}
          >
            <div className="font-semibold">
              {checkedRecord.isCorrect ? '✓ Верно' : '✗ Неверно — добавлено в Errors'}
            </div>
            {!checkedRecord.isCorrect && (
              <div className="font-mono text-[#E4E4E7]">
                Правильно: {currentQuestion.correctAnswer}
              </div>
            )}
            <p className="text-[#E4E4E7]/90 leading-relaxed">
              {currentQuestion.explanation}
            </p>
          </div>
        )}
      </article>

      {mode === 'quick' && !checkedRecord ? (
        <button
          type="button"
          disabled={!hasAnswer}
          onClick={handleCheckQuick}
          className="w-full rounded-xl bg-[#E4E4E7] py-3.5 text-sm font-semibold text-[#0A0A0A] transition-colors hover:bg-white disabled:opacity-40"
        >
          Проверить ответ
        </button>
      ) : (
        <button
          type="button"
          disabled={mode === 'simulation' && !hasAnswer}
          onClick={handleAdvance}
          className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#E4E4E7] py-3.5 text-sm font-semibold text-[#0A0A0A] transition-colors hover:bg-white disabled:opacity-40"
        >
          {isLast ? 'Завершить сессию' : 'Следующий вопрос'}
          <ArrowRight className="h-4 w-4" />
        </button>
      )}
    </div>
  );
}
