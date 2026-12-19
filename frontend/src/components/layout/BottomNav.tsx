import { AlertTriangle, BookOpen, ClipboardCheck, PenLine } from 'lucide-react';
import type { ComponentType } from 'react';
import { useAppStore } from '../../store/useAppStore';
import type { TabId } from '../../types';

interface NavItem {
  id: TabId;
  label: string;
  icon: ComponentType<{ className?: string }>;
}

const NAV_ITEMS: NavItem[] = [
  { id: 'rules', label: 'Rules', icon: BookOpen },
  { id: 'exams', label: 'Exams', icon: ClipboardCheck },
  { id: 'practice', label: 'Practice', icon: PenLine },
  { id: 'errors', label: 'Errors', icon: AlertTriangle },
];

export function BottomNav() {
  const { activeTab, setActiveTab, dueErrorsCount } = useAppStore();

  return (
    <nav
      aria-label="Основная навигация"
      className="fixed inset-x-0 bottom-0 z-30 border-t border-[#262626] bg-[#0A0A0A]/95 backdrop-blur-md pb-safe"
    >
      <div className="mx-auto grid h-16 max-w-md grid-cols-4">
        {NAV_ITEMS.map(({ id, label, icon: Icon }) => {
          const active = activeTab === id;
          const showBadge = id === 'errors' && dueErrorsCount > 0;
          return (
            <button
              key={id}
              type="button"
              onClick={() => setActiveTab(id)}
              aria-current={active ? 'page' : undefined}
              className={`relative flex flex-col items-center justify-center gap-1 transition-colors ${
                active ? 'text-[#E4E4E7]' : 'text-[#71717A] hover:text-[#A1A1AA]'
              }`}
            >
              {active && (
                <span className="absolute top-0 h-0.5 w-8 rounded-full bg-[#E4E4E7]" />
              )}
              <span className="relative">
                <Icon className="h-5 w-5" />
                {showBadge && (
                  <span className="absolute -right-2.5 -top-1.5 flex h-4 min-w-4 items-center justify-center rounded-full bg-[#EF4444] px-1 font-mono text-[10px] font-bold leading-none text-white">
                    {dueErrorsCount > 99 ? '99+' : dueErrorsCount}
                  </span>
                )}
              </span>
              <span className={`text-[11px] leading-none ${active ? 'font-semibold' : 'font-medium'}`}>
                {label}
              </span>
            </button>
          );
        })}
      </div>
    </nav>
  );
}
