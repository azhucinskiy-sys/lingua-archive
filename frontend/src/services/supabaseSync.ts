import { supabase } from '../lib/supabase';
import type { Language, UserProfile } from '../types';

const CODE_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';

export function generateFriendCode(): string {
  let suffix = '';
  for (let i = 0; i < 5; i += 1) {
    suffix += CODE_ALPHABET[Math.floor(Math.random() * CODE_ALPHABET.length)];
  }
  return `LA-${suffix}`;
}

export interface ProgressSnapshot {
  completed_count: number;
  streak: number;
  errors_count: number;
  active_lang: Language;
}

function getClient() {
  if (!supabase) {
    throw new Error('Supabase не настроен в переменных окружения.');
  }
  return supabase;
}

export async function fetchOrCreateProfile(params: {
  id: string;
  email: string;
  username?: string;
  progress: ProgressSnapshot;
}): Promise<UserProfile> {
  const client = getClient();

  const { data: existing, error: fetchError } = await client
    .from('profiles')
    .select('id, email, username, friend_code, completed_count, streak, errors_count, active_lang, updated_at')
    .eq('id', params.id)
    .maybeSingle();

  if (fetchError) {
    throw new Error(fetchError.message);
  }
  if (existing) {
    return existing as UserProfile;
  }

  const fallbackName = params.email.split('@')[0]?.trim() || 'Learner';
  const username = params.username?.trim() || fallbackName;
  const nowIso = new Date().toISOString();

  // Retry once on rare friend_code collision
  let lastError: string | null = null;
  for (let attempt = 0; attempt < 3; attempt += 1) {
    const newProfile = {
      id: params.id,
      email: params.email,
      username,
      friend_code: generateFriendCode(),
      completed_count: params.progress.completed_count,
      streak: params.progress.streak,
      errors_count: params.progress.errors_count,
      active_lang: params.progress.active_lang,
      updated_at: nowIso,
    };

    const { data: inserted, error: insertError } = await client
      .from('profiles')
      .upsert(newProfile, { onConflict: 'id' })
      .select('id, email, username, friend_code, completed_count, streak, errors_count, active_lang, updated_at')
      .single();

    if (!insertError && inserted) {
      return inserted as UserProfile;
    }
    lastError = insertError?.message ?? 'Не удалось создать профиль.';
  }

  throw new Error(lastError ?? 'Не удалось создать профиль.');
}

export async function syncProfileProgress(
  userId: string,
  progress: ProgressSnapshot
): Promise<UserProfile> {
  const client = getClient();
  const updatedAt = new Date().toISOString();

  const { data, error } = await client
    .from('profiles')
    .update({
      completed_count: progress.completed_count,
      streak: progress.streak,
      errors_count: progress.errors_count,
      active_lang: progress.active_lang,
      updated_at: updatedAt,
    })
    .eq('id', userId)
    .select('id, email, username, friend_code, completed_count, streak, errors_count, active_lang, updated_at')
    .single();

  if (error || !data) {
    throw new Error(error?.message ?? 'Не удалось синхронизировать прогресс.');
  }
  return data as UserProfile;
}

export async function fetchFriendsList(userId: string): Promise<UserProfile[]> {
  const client = getClient();

  const { data: links, error: linksError } = await client
    .from('friendships')
    .select('friend_id')
    .eq('user_id', userId);

  if (linksError) {
    throw new Error(linksError.message);
  }

  const friendIds = (links ?? []).map((row) => String(row.friend_id));
  if (friendIds.length === 0) return [];

  const { data: profiles, error: profilesError } = await client
    .from('profiles')
    .select('id, email, username, friend_code, completed_count, streak, errors_count, active_lang, updated_at')
    .in('id', friendIds)
    .order('updated_at', { ascending: false });

  if (profilesError) {
    throw new Error(profilesError.message);
  }
  return (profiles ?? []) as UserProfile[];
}

export async function addFriendByQuery(userId: string, rawQuery: string): Promise<UserProfile> {
  const client = getClient();
  const query = rawQuery.trim();
  if (!query) {
    throw new Error('Введите friend_code или username.');
  }

  let match: UserProfile | null = null;

  const { data: byCode, error: codeErr } = await client
    .from('profiles')
    .select('id, email, username, friend_code, completed_count, streak, errors_count, active_lang, updated_at')
    .ilike('friend_code', query)
    .maybeSingle();

  if (codeErr) {
    throw new Error(codeErr.message);
  }
  if (byCode) {
    match = byCode as UserProfile;
  } else {
    const { data: byName, error: nameErr } = await client
      .from('profiles')
      .select('id, email, username, friend_code, completed_count, streak, errors_count, active_lang, updated_at')
      .ilike('username', query)
      .limit(1)
      .maybeSingle();

    if (nameErr) {
      throw new Error(nameErr.message);
    }
    if (byName) {
      match = byName as UserProfile;
    }
  }

  if (!match) {
    throw new Error('Пользователь с таким friend_code или никнеймом не найден.');
  }
  if (match.id === userId) {
    throw new Error('Нельзя добавить самого себя в друзья.');
  }

  const { error: insertErr } = await client
    .from('friendships')
    .insert({ user_id: userId, friend_id: match.id });

  if (insertErr) {
    if (insertErr.code === '23505') {
      throw new Error('Этот пользователь уже в списке друзей.');
    }
    throw new Error(insertErr.message);
  }

  return match;
}

export async function removeFriendById(userId: string, friendId: string): Promise<void> {
  const client = getClient();
  const { error } = await client
    .from('friendships')
    .delete()
    .eq('user_id', userId)
    .eq('friend_id', friendId);

  if (error) {
    throw new Error(error.message);
  }
}
