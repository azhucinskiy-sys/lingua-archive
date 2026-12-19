import { useAppStore } from '../../store/useAppStore';
import type { CompareItem, RuleCategory } from '../../types';

const CATEGORY_LABELS: Record<RuleCategory, string> = {
  tenses: 'Tenses',
  grammar: 'Grammar',
  syntax: 'Syntax',
};

export function CompareView({ items }: { items: CompareItem[] }) {
  const { language } = useAppStore();

  return (
    <div className="space-y-4">
      {items.map((item) => (
        <article
          key={item.id}
          className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-3"
        >
          <div className="space-y-1.5">
            <div className="flex items-start justify-between gap-3">
              <h2 className="text-base font-semibold tracking-tight text-white leading-snug">
                {item.topic}
              </h2>
              <span className="shrink-0 rounded-md border border-[#262626] bg-[#1C1C1E] px-2 py-0.5 text-[11px] font-medium text-[#A1A1AA]">
                {CATEGORY_LABELS[item.category]}
              </span>
            </div>
            <p className="text-xs text-[#A1A1AA] leading-relaxed">{item.summary}</p>
          </div>

          <div className="space-y-2">
            {item.blocks.map((block) => {
              const isActive = block.language === language;
              return (
                <div
                  key={`${item.id}-${block.language}`}
                  className={`rounded-lg border bg-[#1C1C1E] p-3 space-y-1.5 transition-colors ${
                    isActive ? 'border-[#52525B]' : 'border-[#262626]'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex min-w-0 items-center gap-2">
                      <span
                        className={`shrink-0 rounded px-1.5 py-0.5 font-mono text-[10px] font-semibold ${
                          isActive
                            ? 'bg-[#E4E4E7] text-[#0A0A0A]'
                            : 'border border-[#262626] bg-[#141414] text-[#A1A1AA]'
                        }`}
                      >
                        {block.language}
                      </span>
                      <span className="truncate text-sm font-semibold text-white">
                        {block.title}
                      </span>
                    </div>
                    <span className="shrink-0 rounded border border-[#262626] bg-[#141414] px-1.5 py-0.5 font-mono text-[10px] text-[#E4E4E7]">
                      {block.level}
                    </span>
                  </div>

                  <div className="rounded-md border border-[#262626] bg-[#141414] px-2.5 py-1.5 font-mono text-xs text-[#E4E4E7]">
                    {block.formula}
                  </div>

                  <div className="text-xs font-medium text-white">{block.example}</div>
                  <div className="text-[11px] text-[#A1A1AA] leading-snug">{block.note}</div>
                </div>
              );
            })}
          </div>
        </article>
      ))}
    </div>
  );
}
