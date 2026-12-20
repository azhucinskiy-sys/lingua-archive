import { useEffect, useState } from 'react';
import { isErrorDue, useAppStore } from '../../store/useAppStore';
import type { ErrorLogItem } from '../../types';
import { ErrorLog } from './ErrorLog';
import { ReviewSession } from './ReviewSession';

export function ErrorsScreen() {
  const { language, errors } = useAppStore();
  const [reviewQueue, setReviewQueue] = useState<ErrorLogItem[] | null>(null);

  useEffect(() => {
    setReviewQueue(null);
  }, [language]);

  const handleStartReview = () => {
    const nowMs = Date.now();
    const due = errors
      .filter((item) => item.language === language && isErrorDue(item, nowMs))
      .sort((a, b) => a.nextReviewAt - b.nextReviewAt);
    if (due.length > 0) {
      setReviewQueue(due);
    }
  };

  if (reviewQueue !== null) {
    return (
      <ReviewSession
        items={reviewQueue}
        onFinish={() => setReviewQueue(null)}
      />
    );
  }

  return <ErrorLog onStartReview={handleStartReview} />;
}
