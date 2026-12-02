-- Run once in Supabase > SQL Editor
create table if not exists public.history (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  t bigint not null,                -- client timestamp (ms), unique per user
  y numeric(3,1) not null,          -- predicted score
  h int not null,                   -- habit score
  v jsonb not null,                 -- inputs used
  created_at timestamptz not null default now(),
  unique (user_id, t)
);

alter table public.history enable row level security;

create policy "history_select_own" on public.history for select using (auth.uid() = user_id);
create policy "history_insert_own" on public.history for insert with check (auth.uid() = user_id);
create policy "history_delete_own" on public.history for delete using (auth.uid() = user_id);
