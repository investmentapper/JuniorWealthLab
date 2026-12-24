-- Run this in Supabase: SQL Editor -> New query -> paste -> Run.
-- Safe to run again (for example after an update): it only adds what's missing.

create table if not exists public.profiles (
  id uuid primary key default gen_random_uuid(),
  email text not null unique,
  username text not null,
  username_key text not null unique,          -- lowercase copy, so "Sam" and "sam" can't both exist
  discord_webhook text,
  created_at timestamptz not null default now(),
  constraint username_format check (username ~ '^[A-Za-z0-9_]{3,20}$'),
  constraint username_key_matches check (username_key = lower(username)),
  constraint email_lowercase check (email = lower(email))
);

create table if not exists public.watchlists (
  id uuid primary key default gen_random_uuid(),
  profile_id uuid not null references public.profiles(id) on delete cascade,
  name text not null check (char_length(name) between 1 and 40),
  tickers text[] not null default '{}',
  alert_days int[] not null default '{1,7}',
  created_at timestamptz not null default now(),
  unique (profile_id, name)
);

create index if not exists watchlists_profile_id_idx on public.watchlists (profile_id);

-- Lock both tables. With row level security on and no policies, nobody can read or
-- write them with the public "anon" key. The website uses the secret service role
-- key on the server, which is allowed through.
alter table public.profiles enable row level security;
alter table public.watchlists enable row level security;

-- ---------- Extra protection ----------
-- Belt and braces: remove every permission the public keys could have on these tables.
revoke all on public.profiles from anon, authenticated;
revoke all on public.watchlists from anon, authenticated;

-- The database itself refuses bad data, even if the app had a bug.
alter table public.profiles drop constraint if exists webhook_format;
alter table public.profiles add constraint webhook_format check (
  discord_webhook is null
  or discord_webhook ~ '^https://((ptb|canary)\.)?discord(app)?\.com/api/webhooks/[0-9]+/[A-Za-z0-9_-]+$'
);
alter table public.profiles drop constraint if exists email_length;
alter table public.profiles add constraint email_length check (char_length(email) <= 254);

alter table public.watchlists drop constraint if exists name_format;
alter table public.watchlists add constraint name_format check (name ~ '^[A-Za-z0-9 _.&''()!-]{1,40}$');
alter table public.watchlists drop constraint if exists tickers_limit;
alter table public.watchlists add constraint tickers_limit check (cardinality(tickers) <= 50);
alter table public.watchlists drop constraint if exists alert_days_valid;
alter table public.watchlists add constraint alert_days_valid check (
  alert_days <@ array[0, 1, 3, 7, 14] and cardinality(alert_days) between 1 and 5
);

-- At most 20 watchlists per account.
create or replace function public.enforce_watchlist_limit()
returns trigger
language plpgsql
set search_path = public
as $$
begin
  if (select count(*) from public.watchlists where profile_id = new.profile_id) >= 20 then
    raise exception 'watchlist limit reached';
  end if;
  return new;
end;
$$;
revoke execute on function public.enforce_watchlist_limit() from public, anon, authenticated;
drop trigger if exists watchlist_limit on public.watchlists;
create trigger watchlist_limit before insert on public.watchlists
  for each row execute function public.enforce_watchlist_limit();

-- ---------- Education: lesson history ----------
-- One row each time someone finishes a lesson quiz.
create table if not exists public.lesson_attempts (
  id bigint generated always as identity primary key,
  profile_id uuid not null references public.profiles(id) on delete cascade,
  lesson_id text not null check (lesson_id ~ '^[a-z0-9-]{2,60}$'),
  score int not null,
  total int not null,
  created_at timestamptz not null default now(),
  constraint score_valid check (total between 1 and 60 and score between 0 and total)
);
create index if not exists lesson_attempts_profile_idx on public.lesson_attempts (profile_id, created_at desc);
alter table public.lesson_attempts enable row level security;
revoke all on public.lesson_attempts from anon, authenticated;
grant all on table public.lesson_attempts to service_role;

-- ---------- Education: certificates ----------
-- One certificate per account, created after passing the final exam (85%+).
create table if not exists public.certificates (
  profile_id uuid primary key references public.profiles(id) on delete cascade,
  cert_id text not null unique check (cert_id ~ '^JWL-[A-Z2-9]{4}-[A-Z2-9]{4}$'),
  full_name text not null check (char_length(full_name) between 2 and 60),
  score int not null,
  total int not null,
  issued_at timestamptz not null default now(),
  constraint certificate_score_valid check (total between 1 and 60 and score between 0 and total and score * 100 >= total * 85)
);
alter table public.certificates enable row level security;
revoke all on public.certificates from anon, authenticated;
grant all on table public.certificates to service_role;
