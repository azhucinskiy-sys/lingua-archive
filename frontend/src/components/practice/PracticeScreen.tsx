import { BookOpen, Layers, Mic, PenLine } from 'lucide-react';
import { useEffect, useState, type ComponentType } from 'react';
import { fetchBackendHealth } from '../../services/api';
import type { BackendHealth, PracticeSubTab } from '../../types';
import { ReadingTab } from './ReadingTab';
import { SpeakingTab } from './SpeakingTab';
import { VocabTab } from './VocabTab';
import { WritingTab } from './WritingTab';

const SUB_TABS: { id: PracticeSubTab; label: string; icon: ComponentType<{ className?: string }> }[] = [
  { id: 'writing', label: 'Writing', icon: PenLine },
  { id: 'speaking', label: 'Speaking', icon: Mic },
  { id: 'reading', label: 'Reading', icon: BookOpen },
  { id: 'vocab', label: 'Словарь', icon: Layers },
];

export function PracticeScreen() {
  const [subTab, setSubTab] = useState<PracticeSubTab>('writing');
  const [health, setHealth] = useState<BackendHealth | null>(null);

  useEffect(() => {
    let active = true;
    fetchBackendHealth().then((result) => {
      if (active) setHealth(result);
    });
    return () => {
      active = false;
    };
  }, []);

  const aiReady = Boolean(health?.ollama);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between px-0.5 text-[11px] text-[#A1A1AA]">
        <span>Practice Studio</span>
        <span className="inline-flex items-center gap-1.5 font-mono">
          <span
            className={`h-1.5 w-1.5 rounded-full ${
              aiReady ? 'bg-[#22C55E]' : health ? 'bg-[#F59E0B]' : 'bg-[#71717A]'
            }`}
          />
          {aiReady
            ? `Ollama · ${health?.model}`
            : health
              ? 'Backend OK · Ollama off'
              : 'AI Offline'}
        </span>
      </div>

      <div
        role="tablist"
        aria-label="Режим практики"
        className="grid grid-cols-4 gap-1 rounded-lg border border-[#262626] bg-[#141414] p-1"
      >
        {SUB_TABS.map(({ id, label, icon: Icon }) => {
          const active = subTab === id;
          return (
            <button
              key={id}
              type="button"
              role="tab"
              aria-selected={active}
              onClick={() => setSubTab(id)}
              className={`flex items-center justify-center gap-1 rounded-md px-1 py-2 text-[11px] font-semibold transition-colors ${
                active
                  ? 'bg-[#E4E4E7] text-[#0A0A0A]'
                  : 'text-[#A1A1AA] hover:text-white'
              }`}
            >
              <Icon className="h-3.5 w-3.5 shrink-0" />
              <span className="truncate">{label}</span>
            </button>
          );
        })}
      </div>

      {subTab === 'writing' && <WritingTab />}
      {subTab === 'speaking' && (
        <SpeakingTab whisperAvailable={Boolean(health?.whisperAvailable)} />
      )}
      {subTab === 'reading' && <ReadingTab onOpenVocabTab={() => setSubTab('vocab')} />}
      {subTab === 'vocab' && <VocabTab />}
    </div>
  );
}
