import type { BackendHealth, Language, SpeakingFeedback, WritingFeedback } from '../types';

export const API_BASE_URL = (import.meta.env.VITE_API_URL as string | undefined) || 'http://localhost:8000';

async function parseErrorMessage(response: Response): Promise<string> {
  try {
    const data = (await response.json()) as { detail?: string };
    if (data.detail) return data.detail;
  } catch {
    // Fallback to HTTP status text
  }
  return `HTTP ${response.status}: ${response.statusText || 'ошибка сервера'}`;
}

export async function fetchBackendHealth(): Promise<BackendHealth | null> {
  try {
    const controller = new AbortController();
    const timer = window.setTimeout(() => controller.abort(), 2500);
    const resp = await fetch(`${API_BASE_URL}/api/health`, { signal: controller.signal });
    window.clearTimeout(timer);
    if (!resp.ok) return null;
    return (await resp.json()) as BackendHealth;
  } catch {
    return null;
  }
}

export async function evaluateWriting(params: {
  language: Language;
  taskId: string;
  taskTitle: string;
  taskPrompt: string;
  text: string;
}): Promise<WritingFeedback> {
  const resp = await fetch(`${API_BASE_URL}/api/practice/writing`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params),
  });
  if (!resp.ok) {
    throw new Error(await parseErrorMessage(resp));
  }
  return (await resp.json()) as WritingFeedback;
}

export async function transcribeSpeakingAudio(
  audioBlob: Blob,
  language: Language
): Promise<{ transcript: string; language: Language }> {
  const formData = new FormData();
  formData.append('audio', audioBlob, 'recording.webm');
  formData.append('language', language);

  const resp = await fetch(`${API_BASE_URL}/api/practice/speaking/transcribe`, {
    method: 'POST',
    body: formData,
  });
  if (!resp.ok) {
    throw new Error(await parseErrorMessage(resp));
  }
  return (await resp.json()) as { transcript: string; language: Language };
}

export async function evaluateSpeaking(params: {
  language: Language;
  cardId: string;
  question: string;
  transcript: string;
}): Promise<SpeakingFeedback> {
  const resp = await fetch(`${API_BASE_URL}/api/practice/speaking/evaluate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params),
  });
  if (!resp.ok) {
    throw new Error(await parseErrorMessage(resp));
  }
  return (await resp.json()) as SpeakingFeedback;
}
