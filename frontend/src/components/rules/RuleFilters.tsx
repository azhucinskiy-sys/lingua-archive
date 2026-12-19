import { useAppStore } from '../../store/useAppStore';
import type { RuleFilter } from '../../types';

const FILTERS: { id: RuleFilter; label: string }[] = [
  { id: 'all', label: 'All' },
  { id: 'tenses', label: 'Tenses' },
  { id: 'grammar', label: 'Grammar' },
  { id: 'syntax', label: 'Syntax' },
  { id: 'compare', label: 'Compare' },
];

export function RuleFilters({ counts }: { counts?: Record<RuleFilter, number> }) {
  const { ruleFilter, setRuleFilter } = useAppStore();

  return (
    <div className="no-scrollbar flex items-center gap-2 overflow-x-auto pb-1">
      {FILTERS.map(({ id, label }) => {
        const active = ruleFilter === id;
        const count = counts?.[id];
        return (
          <button
            key={id}
            type="button"
            onClick={() => setRuleFilter(id)}
            className={`shrink-0 rounded-full px-3.5 py-1.5 text-xs transition-colors ${
              active
                ? 'bg-[#E4E4E7] font-semibold text-[#0A0A0A]'
                : 'border border-[#262626] bg-[#141414] font-medium text-[#A1A1AA] hover:text-white'
            }`}
          >
            {label}
            {typeof count === 'number' ? (
              <span
                className={`ml-1 font-mono text-[11px] ${
                  active ? 'text-[#0A0A0A]/70' : 'text-[#71717A]'
                }`}
              >
                ({count})
              </span>
            ) : null}
          </button>
        );
      })}
    </div>
  );
}
