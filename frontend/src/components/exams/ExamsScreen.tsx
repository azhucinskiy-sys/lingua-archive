import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { EXAMS_BY_LANGUAGE } from '../../data/exams';
import { useAppStore } from '../../store/useAppStore';
import type {
  CefrLevel,
  ExamMode,
  ExamQuestion,
  QuestionSkill,
  QuizAnswerRecord,
} from '../../types';
import { ExamResults } from './ExamResults';
import { ExamSelector } from './ExamSelector';
import { QuizRunner } from './QuizRunner';

type ScreenPhase = 'selector' | 'running' | 'results';

function shuffle<T>(list: T[]): T[] {
  const copy = [...list];
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

function matchesSkill(q: ExamQuestion, skill: QuestionSkill): boolean {
  if (skill === 'all') return true;
  const cat = q.category.toLowerCase();
  if (skill === 'translation') {
    return q.type === 'translation' || cat.includes('translation');
  }
  if (skill === 'word-order') {
    return q.type === 'word-order';
  }
  if (skill === 'vocabulary') {
    return (
      cat.includes('vocab') ||
      cat.includes('collocation') ||
      cat.includes('wortschatz') ||
      cat.includes('lexique')
    );
  }
  // grammar
  return (
    !cat.includes('vocab') &&
    !cat.includes('collocation') &&
    !cat.includes('wortschatz') &&
    !cat.includes('lexique') &&
    q.type !== 'translation' &&
    q.type !== 'word-order'
  );
}

function prepareQuestionForRun(q: ExamQuestion): ExamQuestion {
  const cloned: ExamQuestion = { ...q };
  if (q.options && q.options.length > 0) {
    cloned.options = shuffle(q.options);
  }
  if (q.type === 'word-order' && q.tokens && q.tokens.length > 0) {
    let shuffledTokens = shuffle(q.tokens);
    if (q.tokens.length > 2) {
      for (let attempt = 0; attempt < 8; attempt += 1) {
        if (shuffledTokens.join(' ') !== q.correctAnswer) break;
        shuffledTokens = shuffle(q.tokens);
      }
    }
    cloned.tokens = shuffledTokens;
  }
  return cloned;
}

export function ExamsScreen() {
  const {
    language,
    examHistory,
    recordExamResult,
    seenQuestionIds,
    markQuestionsSeen,
    resetSeenQuestions,
  } = useAppStore();
  const dataset = EXAMS_BY_LANGUAGE[language];

  const [phase, setPhase] = useState<ScreenPhase>('selector');
  const [selectedTrackId, setSelectedTrackId] = useState(dataset.tracks[0].id);
  const [selectedLevel, setSelectedLevel] = useState<CefrLevel | 'ALL'>('ALL');
  const [selectedSkill, setSelectedSkill] = useState<QuestionSkill>('all');
  const [mode, setMode] = useState<ExamMode>('quick');
  const [sessionQuestions, setSessionQuestions] = useState<ExamQuestion[]>([]);
  const [results, setResults] = useState<QuizAnswerRecord[]>([]);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);
  const lastSessionIdsRef = useRef<Set<string>>(new Set());

  useEffect(() => {
    setSelectedTrackId(dataset.tracks[0].id);
    setSelectedLevel('ALL');
    setSelectedSkill('all');
    setPhase('selector');
    setSessionQuestions([]);
    setResults([]);
    lastSessionIdsRef.current = new Set();
  }, [language, dataset.tracks]);

  const activeTrack =
    dataset.tracks.find((t) => t.id === selectedTrackId) ?? dataset.tracks[0];

  const filteredQuestions = useMemo(() => {
    const byTrack = dataset.questions.filter((q) => q.trackIds.includes(activeTrack.id));
    const byLevel =
      selectedLevel === 'ALL'
        ? byTrack
        : byTrack.filter((q) => q.level === selectedLevel);
    const pool = byLevel.length > 0 ? byLevel : byTrack;
    return pool.filter((q) => matchesSkill(q, selectedSkill));
  }, [dataset.questions, activeTrack.id, selectedLevel, selectedSkill]);

  const seenSet = useMemo(() => new Set(seenQuestionIds), [seenQuestionIds]);

  const unseenCount = useMemo(
    () => filteredQuestions.filter((q) => !seenSet.has(q.id)).length,
    [filteredQuestions, seenSet]
  );

  const seenTotalCount = useMemo(
    () => seenQuestionIds.filter((id) => id.startsWith(`${language.toLowerCase()}-`)).length,
    [seenQuestionIds, language]
  );

  const lastResult = useMemo(
    () => examHistory.find((entry) => entry.language === language),
    [examHistory, language]
  );

  const handleStart = useCallback(() => {
    const size = mode === 'quick' ? 6 : 12;
    const unseen = filteredQuestions.filter((q) => !seenSet.has(q.id));
    const seen = filteredQuestions.filter((q) => seenSet.has(q.id));

    let picked: ExamQuestion[];
    if (unseen.length === 0 && filteredQuestions.length > 0) {
      // Pool fully cycled: restart tracking cleanly while avoiding the immediate previous set
      resetSeenQuestions(language);
      const fallback = filteredQuestions.filter((q) => !lastSessionIdsRef.current.has(q.id));
      const base = fallback.length >= Math.min(size, filteredQuestions.length) ? fallback : filteredQuestions;
      picked = shuffle(base).slice(0, size);
    } else {
      picked = shuffle(unseen).slice(0, size);
      if (picked.length < size && seen.length > 0) {
        const refill = shuffle(
          seen.filter((q) => !lastSessionIdsRef.current.has(q.id))
        );
        picked = [...picked, ...refill].slice(0, size);
      }
      if (picked.length < size && seen.length > 0) {
        const pickedIds = new Set(picked.map((q) => q.id));
        const extra = shuffle(seen.filter((q) => !pickedIds.has(q.id)));
        picked = [...picked, ...extra].slice(0, size);
      }
    }

    lastSessionIdsRef.current = new Set(picked.map((q) => q.id));
    setSessionQuestions(picked.map(prepareQuestionForRun));
    setResults([]);
    setElapsedSeconds(0);
    setPhase('running');
  }, [filteredQuestions, language, mode, resetSeenQuestions, seenSet]);

  const handleComplete = useCallback(
    (finalRecords: QuizAnswerRecord[], duration: number) => {
      const score = finalRecords.filter((r) => r.isCorrect).length;
      markQuestionsSeen(finalRecords.map((r) => r.question.id));
      setResults(finalRecords);
      setElapsedSeconds(duration);
      setPhase('results');
      recordExamResult({
        id: `exam-${Date.now()}`,
        language,
        trackName: activeTrack.name,
        level: selectedLevel,
        mode,
        score,
        total: finalRecords.length,
        durationSeconds: duration,
        completedAt: new Date().toISOString(),
      });
    },
    [activeTrack.name, language, markQuestionsSeen, mode, recordExamResult, selectedLevel]
  );

  if (phase === 'running' && sessionQuestions.length > 0) {
    return (
      <QuizRunner
        questions={sessionQuestions}
        mode={mode}
        trackName={activeTrack.name}
        durationSeconds={mode === 'quick' ? 300 : 600}
        onComplete={handleComplete}
        onExit={() => setPhase('selector')}
      />
    );
  }

  if (phase === 'results') {
    return (
      <ExamResults
        trackName={activeTrack.name}
        mode={mode}
        records={results}
        elapsedSeconds={elapsedSeconds}
        onRetry={handleStart}
        onBack={() => setPhase('selector')}
      />
    );
  }

  return (
    <ExamSelector
      tracks={dataset.tracks}
      selectedTrackId={activeTrack.id}
      onSelectTrack={(id) => {
        setSelectedTrackId(id);
        setSelectedLevel('ALL');
      }}
      selectedLevel={selectedLevel}
      onSelectLevel={setSelectedLevel}
      selectedSkill={selectedSkill}
      onSelectSkill={setSelectedSkill}
      mode={mode}
      onSelectMode={setMode}
      availableCount={filteredQuestions.length}
      unseenCount={unseenCount}
      seenTotalCount={seenTotalCount}
      onResetSeen={() => resetSeenQuestions(language)}
      lastResult={lastResult}
      onStart={handleStart}
    />
  );
}
