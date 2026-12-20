import { BottomNav } from './components/layout/BottomNav';
import { Header } from './components/layout/Header';
import { ErrorsScreen } from './components/errors/ErrorsScreen';
import { ExamsScreen } from './components/exams/ExamsScreen';
import { PracticeScreen } from './components/practice/PracticeScreen';
import { RulesScreen } from './components/rules/RulesScreen';
import { AppProvider, useAppStore } from './store/useAppStore';
import { AuthProvider } from './store/useAuth';

function AppShell() {
  const { activeTab } = useAppStore();

  return (
    <div className="mx-auto flex min-h-dvh max-w-md flex-col bg-[#0A0A0A] text-white sm:border-x sm:border-[#1C1C1E]/60">
      <Header />
      <main className="flex-1 px-4 pt-4 pb-24">
        {activeTab === 'rules' && <RulesScreen />}
        {activeTab === 'exams' && <ExamsScreen />}
        {activeTab === 'practice' && <PracticeScreen />}
        {activeTab === 'errors' && <ErrorsScreen />}
      </main>
      <BottomNav />
    </div>
  );
}

export default function App() {
  return (
    <AppProvider>
      <AuthProvider>
        <AppShell />
      </AuthProvider>
    </AppProvider>
  );
}
