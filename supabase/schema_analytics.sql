-- قبل ما تشتري — privacy-first analytics (v1)
-- No cookies, no IP addresses, no personal data. Aggregate counters only.
-- Writes are open to the public site; reads are admin-only.

create table if not exists public.events (
  id bigserial primary key,
  created_at timestamptz not null default now(),
  kind text not null check (kind in ('view','search','tool','product_click','share','guide_read')),
  path text not null check (char_length(path) between 1 and 200),
  ref_host text check (char_length(ref_host) <= 80),
  product_id text check (char_length(product_id) <= 120),
  tool text check (char_length(tool) <= 60),
  meta jsonb not null default '{}'::jsonb
);
create index if not exists events_created_idx on public.events (created_at desc);
create index if not exists events_kind_idx on public.events (kind, created_at desc);

alter table public.events enable row level security;

drop policy if exists "events: anyone insert" on public.events;
create policy "events: anyone insert" on public.events for insert to anon, authenticated with check (true);

drop policy if exists "events: admin read" on public.events;
create policy "events: admin read" on public.events for select to authenticated using (public.is_admin());

-- keep the table small on the free plan: prune anything older than 180 days when new rows arrive
create or replace function public.events_prune() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if random() < 0.01 then
    delete from public.events where created_at < now() - interval '180 days';
  end if;
  return new;
end $$;
drop trigger if exists events_prune_trg on public.events;
create trigger events_prune_trg before insert on public.events
  for each row execute function public.events_prune();

-- one round trip for the whole dashboard
create or replace function public.analytics_summary(days int default 7)
returns json language plpgsql security definer set search_path = '' as $$
declare
  since timestamptz := now() - make_interval(days => greatest(1, least(days, 180)));
  result json;
begin
  if not public.is_admin() then
    raise exception 'not_admin' using errcode = '42501';
  end if;
  select json_build_object(
    'days', days,
    'views', (select count(*) from public.events where kind = 'view' and created_at >= since),
    'visitors', (select count(distinct meta->>'sid') from public.events where kind = 'view' and created_at >= since and meta ? 'sid'),
    'top_pages', coalesce((select json_agg(t) from (
        select path, count(*) as n from public.events
        where kind = 'view' and created_at >= since group by path order by n desc limit 10) t), '[]'::json),
    'top_products', coalesce((select json_agg(t) from (
        select product_id, count(*) as n from public.events
        where kind = 'product_click' and created_at >= since and product_id is not null
        group by product_id order by n desc limit 10) t), '[]'::json),
    'top_tools', coalesce((select json_agg(t) from (
        select tool, count(*) as n from public.events
        where kind = 'tool' and created_at >= since and tool is not null
        group by tool order by n desc limit 10) t), '[]'::json),
    'top_searches', coalesce((select json_agg(t) from (
        select meta->>'q' as q, count(*) as n from public.events
        where kind = 'search' and created_at >= since and meta ? 'q'
        group by 1 order by n desc limit 10) t), '[]'::json),
    'referrers', coalesce((select json_agg(t) from (
        select coalesce(ref_host,'(مباشر)') as host, count(*) as n from public.events
        where kind = 'view' and created_at >= since group by 1 order by n desc limit 10) t), '[]'::json),
    'shares', (select count(*) from public.events where kind = 'share' and created_at >= since),
    'by_day', coalesce((select json_agg(t) from (
        select to_char(date_trunc('day', created_at), 'YYYY-MM-DD') as d, count(*) as n
        from public.events where kind = 'view' and created_at >= since
        group by 1 order by 1) t), '[]'::json)
  ) into result;
  return result;
end $$;
revoke all on function public.analytics_summary(int) from public, anon;
grant execute on function public.analytics_summary(int) to authenticated;
