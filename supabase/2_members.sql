-- Members who sign in with Google, the days they finish, and bonus content only members can open.
-- Creates new tables, functions and one view only. It changes nothing that already exists.
-- The bonus text itself is NOT in this repository: it lives only in the tmc_bonus table.

create table public.tmc_members (
  id           uuid        primary key references auth.users (id) on delete cascade,
  number       int         generated always as identity unique,
  name         text,
  email        text,
  joined_at    timestamptz not null default now(),
  last_seen_at timestamptz not null default now()
);

create table public.tmc_progress (
  member  uuid        not null references public.tmc_members (id) on delete cascade,
  day     smallint    not null check (day between 1 and 60),
  done_at timestamptz not null default now(),
  primary key (member, day)
);

create table public.tmc_bonus (
  day     smallint primary key check (day between 1 and 60),
  title   text not null,
  intro   text not null,
  file    text not null,
  code    text not null,
  outro   text not null
);

-- Locked: no visitor or member can open these tables directly.
alter table public.tmc_members  enable row level security;
alter table public.tmc_progress enable row level security;
alter table public.tmc_bonus    enable row level security;
revoke all on public.tmc_members, public.tmc_progress, public.tmc_bonus from public, anon, authenticated;

-- For the channel owner, in the Supabase dashboard only.
create view public.tmc_member_list with (security_invoker = on) as
  select m.number, m.name, m.email, m.joined_at, m.last_seen_at,
         count(p.day) as days_done, max(p.day) as furthest_day
  from public.tmc_members m left join public.tmc_progress p on p.member = m.id
  group by m.id order by m.number;
revoke all on public.tmc_member_list from public, anon, authenticated;

-- What a member gets back: only ever their own details.
create function public.tmc_me() returns json
language sql stable security definer set search_path = '' as $$
  select json_build_object('number', m.number, 'name', m.name, 'email', m.email,
    'days', coalesce((select json_agg(p.day order by p.day) from public.tmc_progress p where p.member = m.id), '[]'::json))
  from public.tmc_members m where m.id = (select auth.uid());
$$;

-- Join on the first sign-in, note the visit on later ones, and add days already done on this device.
create function public.tmc_join(p_days int[] default '{}') returns json
language plpgsql security definer set search_path = '' as $$
declare u record;
begin
  select id, email, left(coalesce(raw_user_meta_data ->> 'full_name', raw_user_meta_data ->> 'name'), 80) as name
    into u from auth.users
   where id = (select auth.uid()) and raw_app_meta_data -> 'providers' ? 'google';
  if u.id is null then raise exception 'Sign in with Google first'; end if;

  update public.tmc_members set last_seen_at = now(), name = u.name, email = u.email where id = u.id;
  if not found then
    insert into public.tmc_members (id, name, email) values (u.id, u.name, u.email) on conflict (id) do nothing;
  end if;

  insert into public.tmc_progress (member, day)
  select distinct u.id, d from unnest(p_days[1:60]) as d where d between 1 and 60
  on conflict do nothing;
  return public.tmc_me();
end $$;

create function public.tmc_bonus(p_day int) returns json
language sql stable security definer set search_path = '' as $$
  select json_build_object('title', b.title, 'intro', b.intro, 'file', b.file, 'code', b.code, 'outro', b.outro)
  from public.tmc_bonus b
  where b.day = p_day and exists (select 1 from public.tmc_members m where m.id = (select auth.uid()));
$$;

-- Lets a member delete their own account and everything stored with it. Nobody else's.
create function public.tmc_leave() returns void
language sql security definer set search_path = '' as $$
  delete from auth.users where id = (select auth.uid());
$$;

revoke execute on function public.tmc_me(), public.tmc_join(int[]), public.tmc_bonus(int), public.tmc_leave() from public, anon;
grant  execute on function public.tmc_me(), public.tmc_join(int[]), public.tmc_bonus(int), public.tmc_leave() to authenticated;
