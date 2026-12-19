import { useCallback, useEffect, useMemo, useState } from 'react';
import { EXAMS_BY_LANGUAGE } from '../../data/exams';
import { useAppStore } from '../../store/useAppStore';
import type { CefrLevel, ExamMode, ExamQuestion, QuizAnswerRecord } from '../../types';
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

export function ExamsScreen() {
  const { language, examHistory, recordExamResult } = useAppStore();
  const dataset = EXAMS_BY_LANGUAGE[language];

  const [phase, setPhase] = useState<ScreenPhase>('selector');
  const [selectedTrackId, setSelectedTrackId] = useState(dataset.tracks[0].id);
  const [selectedLevel, setSelectedLevel] = useState<CefrLevel | 'ALL'>('ALL');
  const [mode, setMode] = useState<ExamMode>('quick');
  const [sessionQuestions, setSessionQuestions] = useState<ExamQuestion[]>([]);
  const [results, setResults] = useState<QuizAnswerRecord[]>([]);
  const [elapsedSeconds, setElapsedSeconds] = useState(0);

  useEffect(() => {
    setSelectedTrackId(dataset.tracks[0].id);
    setSelectedLevel('ALL');
    setPhase('selector');
    setSessionQuestions([]);
    setResults([]);
  }, [language, dataset.tracks]);

  const activeTrack =
    dataset.tracks.find((t) => t.id === selectedTrackId) ?? dataset.tracks[0];

  const filteredQuestions = useMemo(() => {
    const byTrack = dataset.questions.filter((q) => q.trackIds.includes(activeTrack.id));
    if (selectedLevel === 'ALL') return byTrack;
    const byLevel = byTrack.filter((q) => q.level === selectedLevel);
    return byLevel.length > 0 ? byLevel : byTrack;
  }, [dataset.questions, activeTrack.id, selectedLevel]);

  const lastResult = useMemo(
    () => examHistory.find((entry) => entry.language === language),
    [examHistory, language]
  );

  const handleStart = useCallback(() => {
    const size = mode === 'quick' ? 5 : 8;
    const picked = shuffle(filteredQuestions).slice(0, size);
    setSessionQuestions(picked);
    setResults([]);
    setElapsedSeconds(0);
    setPhase('running');
  }, [filteredQuestions, mode]);

  const handleComplete = useCallback(
    (finalRecords: QuizAnswerRecord[], duration: number) => {
      const score = finalRecords.filter((r) => r.isCorrect).length;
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
    [activeTrack.name, language, mode, recordExamResult, selectedLevel]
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
      mode={mode}
      onSelectMode={setMode}
      availableCount={filteredQuestions.length}
      lastResult={lastResult}
      onStart={handleStart}
    />
  );
}
