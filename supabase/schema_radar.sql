-- قبل ما تشتري — public radar aggregates (v1)
-- Public readers get aggregate counts only: no session ids, no referrers, no personal data.
-- "Most viewed" and "most searched" come from our own site; they are NOT sales data and the UI says so.

create or replace function public.public_radar(days int default 30)
returns json language plpgsql security definer set search_path = '' as $$
declare
  since timestamptz := now() - make_interval(days => greatest(1, least(days, 180)));
  result json;
begin
  select json_build_object(
    'days', days,
    'views', (select count(*) from public.events where kind = 'view' and created_at >= since),
    'top_pages', coalesce((select json_agg(t) from (
        select path, count(*) as n from public.events
        where kind = 'view' and created_at >= since
        group by path order by n desc, path limit 12) t), '[]'::json),
    'top_products', coalesce((select json_agg(t) from (
        select product_id, count(*) as n from public.events
        where kind = 'product_click' and created_at >= since and product_id is not null
        group by product_id order by n desc limit 12) t), '[]'::json),
    'top_searches', coalesce((select json_agg(t) from (
        select meta->>'q' as q, count(*) as n from public.events
        where kind = 'search' and created_at >= since and meta ? 'q'
        group by 1 order by n desc limit 12) t), '[]'::json),
    'updated_at', to_char(now() at time zone 'Africa/Cairo', 'YYYY-MM-DD HH24:MI')
  ) into result;
  return result;
end $$;
revoke all on function public.public_radar(int) from public;
grant execute on function public.public_radar(int) to anon, authenticated;
