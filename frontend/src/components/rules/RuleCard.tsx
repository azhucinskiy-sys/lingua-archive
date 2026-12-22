import { Play } from 'lucide-react';
import type { FormulaRole, RuleItem } from '../../types';

const ROLE_STYLES: Record<FormulaRole, string> = {
  subject: 'text-white font-medium',
  aux: 'text-[#F59E0B] font-medium',
  verb: 'text-[#22C55E] font-medium',
  object: 'text-[#A1A1AA]',
  operator: 'text-[#71717A]',
  text: 'text-[#E4E4E7]',
};

const ROLE_LEGEND: { role: FormulaRole; label: string; dotClass: string }[] = [
  { role: 'subject', label: 'Subject', dotClass: 'bg-white' },
  { role: 'aux', label: 'Aux', dotClass: 'bg-[#F59E0B]' },
  { role: 'verb', label: 'Verb', dotClass: 'bg-[#22C55E]' },
  { role: 'object', label: 'Object', dotClass: 'bg-[#A1A1AA]' },
];

const CATEGORY_LABELS: Record<RuleItem['category'], string> = {
  tenses: 'Tenses',
  grammar: 'Grammar',
  syntax: 'Syntax',
};

interface RuleCardProps {
  rule: RuleItem;
  questionCount?: number;
  onStartTest?: () => void;
}

export function RuleCard({ rule, questionCount, onStartTest }: RuleCardProps) {
  const presentRoles = new Set(rule.formula.map((token) => token.role));

  return (
    <article className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-4">
      <div className="flex items-start justify-between gap-3">
        <h2 className="text-lg font-semibold tracking-tight text-white leading-snug">
          {rule.title}
        </h2>
        <div className="flex shrink-0 items-center gap-1.5">
          <span className="rounded-md border border-[#262626] bg-[#1C1C1E] px-2 py-0.5 font-mono text-[11px] font-medium text-[#E4E4E7]">
            {rule.level}
          </span>
          <span className="rounded-md border border-[#262626] bg-[#1C1C1E] px-2 py-0.5 text-[11px] font-medium text-[#A1A1AA]">
            {CATEGORY_LABELS[rule.category]}
          </span>
        </div>
      </div>

      <section className="space-y-2">
        <h3 className="text-[11px] font-semibold uppercase tracking-wider text-[#A1A1AA]">
          Формула
        </h3>
        <div className="rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-2.5 font-mono text-sm leading-relaxed">
          {rule.formula.map((token, index) => (
            <span key={`${token.role}-${index}`} className={ROLE_STYLES[token.role]}>
              {token.text}
            </span>
          ))}
        </div>
        <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-[11px] text-[#71717A]">
          {ROLE_LEGEND.filter((item) => presentRoles.has(item.role)).map((item) => (
            <span key={item.role} className="inline-flex items-center gap-1.5">
              <span className={`h-1.5 w-1.5 rounded-full ${item.dotClass}`} />
              {item.label}
            </span>
          ))}
        </div>
      </section>

      <section className="space-y-2">
        <h3 className="text-[11px] font-semibold uppercase tracking-wider text-[#A1A1AA]">
          Когда использовать
        </h3>
        <ul className="space-y-1.5 text-sm text-[#E4E4E7] leading-snug">
          {rule.usage.map((point) => (
            <li key={point} className="flex items-start gap-2">
              <span className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-[#71717A]" />
              <span>{point}</span>
            </li>
          ))}
        </ul>
      </section>

      <section className="space-y-2">
        <h3 className="text-[11px] font-semibold uppercase tracking-wider text-[#A1A1AA]">
          Маркеры
        </h3>
        <div className="flex flex-wrap gap-1.5">
          {rule.signalWords.map((word) => (
            <span
              key={word}
              className="rounded-md border border-[#262626] bg-[#1C1C1E] px-2.5 py-1 font-mono text-xs text-[#E4E4E7]"
            >
              {word}
            </span>
          ))}
        </div>
      </section>

      <section className="space-y-2">
        <h3 className="text-[11px] font-semibold uppercase tracking-wider text-[#A1A1AA]">
          Ловушка
        </h3>
        <div className="space-y-1.5">
          <div className="flex items-start gap-2 rounded-lg border border-[#EF4444]/25 bg-[#EF4444]/10 px-3 py-2 text-sm text-[#FCA5A5]">
            <span className="shrink-0 font-mono text-[#EF4444]">✗</span>
            <span>{rule.commonMistake.wrong}</span>
          </div>
          <div className="flex items-start gap-2 rounded-lg border border-[#22C55E]/25 bg-[#22C55E]/10 px-3 py-2 text-sm text-[#86EFAC]">
            <span className="shrink-0 font-mono text-[#22C55E]">✓</span>
            <span>{rule.commonMistake.right}</span>
          </div>
          <p className="pt-0.5 text-xs text-[#A1A1AA]">{rule.commonMistake.explanation}</p>
        </div>
      </section>

      {onStartTest && questionCount !== undefined && questionCount > 0 && (
        <div className="pt-1">
          <button
            type="button"
            onClick={onStartTest}
            className="flex w-full items-center justify-center gap-1.5 rounded-lg border border-[#262626] bg-[#1C1C1E] py-2.5 text-xs font-semibold text-[#E4E4E7] transition-colors hover:border-[#3F3F46] hover:text-white"
          >
            <Play className="h-3.5 w-3.5 fill-current" />
            Пройти тест по правилу ({questionCount})
          </button>
        </div>
      )}
    </article>
  );
}
