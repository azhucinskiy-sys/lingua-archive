-- LinguaArchive Supabase Schema (idempotent)
-- Run in Supabase Dashboard -> SQL Editor

create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  email text not null default '',
  username text not null,
  friend_code text not null unique,
  completed_count integer not null default 0,
  streak integer not null default 0,
  errors_count integer not null default 0,
  active_lang text not null default 'EN' check (active_lang in ('EN', 'DE', 'FR', 'BG')),
  updated_at timestamptz not null default now()
);

create index if not exists idx_profiles_username_lower on public.profiles (lower(username));
create index if not exists idx_profiles_friend_code_upper on public.profiles (upper(friend_code));

create table if not exists public.friendships (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles(id) on delete cascade,
  friend_id uuid not null references public.profiles(id) on delete cascade,
  created_at timestamptz not null default now(),
  constraint friendships_no_self check (user_id <> friend_id),
  constraint friendships_unique_pair unique (user_id, friend_id)
);

alter table public.profiles enable row level security;
alter table public.friendships enable row level security;

drop policy if exists "Profiles readable by authenticated users" on public.profiles;
create policy "Profiles readable by authenticated users"
  on public.profiles for select
  to authenticated
  using (true);

drop policy if exists "Users insert own profile" on public.profiles;
create policy "Users insert own profile"
  on public.profiles for insert
  to authenticated
  with check (auth.uid() = id);

drop policy if exists "Users update own profile" on public.profiles;
create policy "Users update own profile"
  on public.profiles for update
  to authenticated
  using (auth.uid() = id)
  with check (auth.uid() = id);

drop policy if exists "Users read own friendships" on public.friendships;
create policy "Users read own friendships"
  on public.friendships for select
  to authenticated
  using (auth.uid() = user_id);

drop policy if exists "Users insert own friendships" on public.friendships;
create policy "Users insert own friendships"
  on public.friendships for insert
  to authenticated
  with check (auth.uid() = user_id);

drop policy if exists "Users delete own friendships" on public.friendships;
create policy "Users delete own friendships"
  on public.friendships for delete
  to authenticated
  using (auth.uid() = user_id);
