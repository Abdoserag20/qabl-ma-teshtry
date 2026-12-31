-- قبل ما تشتري — admin layer (v1)
-- Server-side enforcement: every rule below runs inside Postgres. The static page only renders;
-- it can never read or write what RLS refuses, even if someone edits the JS.

-- admin may delete contact messages (read/update policies already exist in schema.sql)
drop policy if exists "contact: admin delete" on public.contact_messages;
create policy "contact: admin delete" on public.contact_messages for delete to authenticated
  using (public.is_admin());

-- change another user's role; never your own (prevents locking the site out of admins)
create or replace function public.set_user_role(target_user uuid, new_role text)
returns void language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then
    raise exception 'not_admin' using errcode = '42501';
  end if;
  if new_role not in ('user','admin') then
    raise exception 'bad_role' using errcode = '22023';
  end if;
  if target_user = auth.uid() then
    raise exception 'cannot_change_self' using errcode = '22023';
  end if;
  update public.profiles set role = new_role, updated_at = now() where id = target_user;
  if not found then
    raise exception 'no_such_user' using errcode = '22023';
  end if;
end $$;
revoke all on function public.set_user_role(uuid, text) from public, anon;
grant execute on function public.set_user_role(uuid, text) to authenticated;

-- dashboard counters, admin only
create or replace function public.admin_stats()
returns json language plpgsql security definer set search_path = '' as $$
begin
  if not public.is_admin() then
    raise exception 'not_admin' using errcode = '42501';
  end if;
  return json_build_object(
    'users',      (select count(*) from public.profiles),
    'admins',     (select count(*) from public.profiles where role = 'admin'),
    'favorites',  (select count(*) from public.favorites),
    'messages',   (select count(*) from public.contact_messages),
    'new_messages', (select count(*) from public.contact_messages where status = 'new')
  );
end $$;
revoke all on function public.admin_stats() from public, anon;
grant execute on function public.admin_stats() to authenticated;

-- site settings: keep a single announcement row readable by everyone (already public read)
insert into public.site_settings (key, value)
values ('announcement', '{"enabled": false, "text": ""}'::jsonb)
on conflict (key) do nothing;
