import { Clock, Play, RotateCcw, ShieldAlert, Zap } from 'lucide-react';
import type {
  CefrLevel,
  ExamMode,
  ExamSessionResult,
  ExamTrack,
  QuestionSkill,
} from '../../types';

const SKILL_OPTIONS: { id: QuestionSkill; label: string }[] = [
  { id: 'all', label: 'All' },
  { id: 'grammar', label: 'Grammar' },
  { id: 'vocabulary', label: 'Vocabulary' },
  { id: 'translation', label: 'Translation' },
  { id: 'word-order', label: 'Word Order' },
];

interface ExamSelectorProps {
  tracks: ExamTrack[];
  selectedTrackId: string;
  onSelectTrack: (trackId: string) => void;
  selectedLevel: CefrLevel | 'ALL';
  onSelectLevel: (level: CefrLevel | 'ALL') => void;
  selectedSkill: QuestionSkill;
  onSelectSkill: (skill: QuestionSkill) => void;
  mode: ExamMode;
  onSelectMode: (mode: ExamMode) => void;
  availableCount: number;
  unseenCount: number;
  seenTotalCount: number;
  onResetSeen: () => void;
  lastResult?: ExamSessionResult;
  onStart: () => void;
}

export function ExamSelector({
  tracks,
  selectedTrackId,
  onSelectTrack,
  selectedLevel,
  onSelectLevel,
  selectedSkill,
  onSelectSkill,
  mode,
  onSelectMode,
  availableCount,
  unseenCount,
  seenTotalCount,
  onResetSeen,
  lastResult,
  onStart,
}: ExamSelectorProps) {
  const activeTrack = tracks.find((t) => t.id === selectedTrackId) ?? tracks[0];
  const sessionSize =
    mode === 'quick' ? Math.min(6, availableCount) : Math.min(12, availableCount);

  return (
    <div className="space-y-4">
      <section className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-3">
        <div className="flex items-center justify-between gap-2">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-[#A1A1AA]">
            Экзаменационный трек
          </h2>
          <div className="flex items-center gap-2">
            <span className="font-mono text-[11px] text-[#E4E4E7]">
              Новых: {unseenCount}/{availableCount}
            </span>
            {seenTotalCount > 0 && (
              <button
                type="button"
                onClick={onResetSeen}
                title="Сбросить историю пройденных вопросов"
                className="inline-flex items-center gap-1 rounded border border-[#262626] bg-[#1C1C1E] px-1.5 py-0.5 text-[10px] text-[#A1A1AA] hover:text-white"
              >
                <RotateCcw className="h-2.5 w-2.5" />
                Сброс
              </button>
            )}
          </div>
        </div>

        <div className="space-y-2">
          {tracks.map((track) => {
            const active = track.id === activeTrack.id;
            return (
              <button
                key={track.id}
                type="button"
                onClick={() => onSelectTrack(track.id)}
                className={`w-full rounded-lg border p-3 text-left transition-colors ${
                  active
                    ? 'border-[#E4E4E7] bg-[#1C1C1E]'
                    : 'border-[#262626] bg-[#1C1C1E]/50 hover:border-[#3F3F46]'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-semibold text-white">{track.name}</span>
                  <span className="font-mono text-[11px] text-[#A1A1AA]">
                    {track.levels.join(' / ')}
                  </span>
                </div>
                <p className="mt-0.5 text-xs text-[#A1A1AA]">{track.subtitle}</p>
              </button>
            );
          })}
        </div>
      </section>

      <section className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-3">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-[#A1A1AA]">
          Раздел и уровень
        </h2>

        <div className="no-scrollbar flex items-center gap-1.5 overflow-x-auto pb-0.5">
          {SKILL_OPTIONS.map((skill) => {
            const active = selectedSkill === skill.id;
            return (
              <button
                key={skill.id}
                type="button"
                onClick={() => onSelectSkill(skill.id)}
                className={`shrink-0 rounded-full px-3 py-1 text-xs transition-colors ${
                  active
                    ? 'bg-[#E4E4E7] font-semibold text-[#0A0A0A]'
                    : 'border border-[#262626] bg-[#1C1C1E] font-medium text-[#A1A1AA] hover:text-white'
                }`}
              >
                {skill.label}
              </button>
            );
          })}
        </div>

        <div className="flex flex-wrap gap-2">
          {(['ALL', ...activeTrack.levels] as const).map((lvl) => {
            const active = selectedLevel === lvl;
            return (
              <button
                key={lvl}
                type="button"
                onClick={() => onSelectLevel(lvl)}
                className={`rounded-lg px-3 py-1.5 font-mono text-xs transition-colors ${
                  active
                    ? 'bg-[#E4E4E7] font-semibold text-[#0A0A0A]'
                    : 'border border-[#262626] bg-[#1C1C1E] font-medium text-[#A1A1AA] hover:text-white'
                }`}
              >
                {lvl === 'ALL' ? 'All Levels' : lvl}
              </button>
            );
          })}
        </div>
      </section>

      <section className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-3">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-[#A1A1AA]">
          Режим прохождения
        </h2>
        <div className="grid grid-cols-2 gap-2">
          <button
            type="button"
            onClick={() => onSelectMode('quick')}
            className={`rounded-lg border p-3 text-left transition-colors space-y-1.5 ${
              mode === 'quick'
                ? 'border-[#E4E4E7] bg-[#1C1C1E]'
                : 'border-[#262626] bg-[#1C1C1E]/50 hover:border-[#3F3F46]'
            }`}
          >
            <div className="flex items-center gap-1.5 text-sm font-semibold text-white">
              <Zap className="h-3.5 w-3.5 text-[#E4E4E7]" />
              Quick 5 min
            </div>
            <p className="text-[11px] leading-snug text-[#A1A1AA]">
              6 новых заданий, подсказки и разбор сразу.
            </p>
          </button>

          <button
            type="button"
            onClick={() => onSelectMode('simulation')}
            className={`rounded-lg border p-3 text-left transition-colors space-y-1.5 ${
              mode === 'simulation'
                ? 'border-[#E4E4E7] bg-[#1C1C1E]'
                : 'border-[#262626] bg-[#1C1C1E]/50 hover:border-[#3F3F46]'
            }`}
          >
            <div className="flex items-center gap-1.5 text-sm font-semibold text-white">
              <ShieldAlert className="h-3.5 w-3.5 text-[#F59E0B]" />
              Simulation
            </div>
            <p className="text-[11px] leading-snug text-[#A1A1AA]">
              12 заданий, строгий таймер, без подсказок.
            </p>
          </button>
        </div>
      </section>

      {lastResult && (
        <div className="flex items-center justify-between rounded-xl border border-[#262626] bg-[#141414] px-4 py-3 text-xs">
          <div className="space-y-0.5">
            <div className="text-[#A1A1AA]">Последний результат</div>
            <div className="font-medium text-white">
              {lastResult.trackName} · {lastResult.level} ·{' '}
              {lastResult.mode === 'quick' ? 'Quick' : 'Simulation'}
            </div>
          </div>
          <div className="flex items-center gap-2">
            <span className="inline-flex items-center gap-1 font-mono text-[11px] text-[#71717A]">
              <Clock className="h-3 w-3" />
              {Math.floor(lastResult.durationSeconds / 60)}:
              {String(lastResult.durationSeconds % 60).padStart(2, '0')}
            </span>
            <span
              className={`rounded-md border px-2 py-0.5 font-mono font-semibold ${
                lastResult.score / Math.max(1, lastResult.total) >= 0.7
                  ? 'border-[#22C55E]/30 bg-[#22C55E]/10 text-[#86EFAC]'
                  : 'border-[#F59E0B]/30 bg-[#F59E0B]/10 text-[#FCD34D]'
              }`}
            >
              {lastResult.score}/{lastResult.total}
            </span>
          </div>
        </div>
      )}

      <button
        type="button"
        disabled={availableCount === 0}
        onClick={onStart}
        className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#E4E4E7] py-3.5 text-sm font-semibold text-[#0A0A0A] transition-colors hover:bg-white active:scale-[0.99] disabled:opacity-40"
      >
        <Play className="h-4 w-4 fill-current" />
        Начать сессию ({sessionSize} зад.)
      </button>
    </div>
  );
}
