-- The Missing Class: anonymous guesses and "day done" counts.
-- Creates new tables and functions only. It changes nothing that already exists,
-- and stops with an error if these names are already taken.
-- No names, emails or IP addresses are stored: only a random ID made in the visitor's browser.

create table public.tmc_guesses (
  day        smallint    not null check (day between 1 and 60),
  device     uuid        not null,
  choice     text        not null check (choice in ('yes', 'no')),
  created_at timestamptz not null default now(),
  primary key (day, device)
);

create table public.tmc_done (
  day        smallint    not null check (day between 1 and 60),
  device     uuid        not null,
  created_at timestamptz not null default now(),
  primary key (day, device)
);

-- Row Level Security on, with no policies: visitors cannot read or write the tables directly.
alter table public.tmc_guesses enable row level security;
alter table public.tmc_done    enable row level security;
revoke all on public.tmc_guesses, public.tmc_done from anon, authenticated;

-- The website may only call these three functions.
create function public.tmc_stats(p_day int) returns json
language sql stable security definer set search_path = '' as $$
  select json_build_object(
    'yes',  (select count(*) from public.tmc_guesses g where g.day = p_day and g.choice = 'yes'),
    'no',   (select count(*) from public.tmc_guesses g where g.day = p_day and g.choice = 'no'),
    'done', (select count(*) from public.tmc_done d where d.day = p_day));
$$;

create function public.tmc_guess(p_day int, p_choice text, p_device uuid) returns json
language plpgsql security definer set search_path = '' as $$
begin
  insert into public.tmc_guesses (day, device, choice) values (p_day, p_device, p_choice)
  on conflict (day, device) do nothing;  -- the first guess counts
  return public.tmc_stats(p_day);
end $$;

create function public.tmc_finish(p_day int, p_device uuid) returns json
language plpgsql security definer set search_path = '' as $$
begin
  insert into public.tmc_done (day, device) values (p_day, p_device)
  on conflict (day, device) do nothing;
  return public.tmc_stats(p_day);
end $$;

revoke execute on function public.tmc_stats(int), public.tmc_guess(int, text, uuid), public.tmc_finish(int, uuid) from public;
grant  execute on function public.tmc_stats(int), public.tmc_guess(int, text, uuid), public.tmc_finish(int, uuid) to anon, authenticated;
