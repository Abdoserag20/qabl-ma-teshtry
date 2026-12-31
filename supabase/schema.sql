-- قبل ما تشتري — schema v1 (Supabase / Postgres)
-- All tables live in the public schema with RLS enabled. No service-role key is ever used in the browser.

-- ---------- profiles ----------
create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  email text,
  full_name text,
  role text not null default 'user' check (role in ('user','admin')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.profiles enable row level security;

drop policy if exists "profiles: read own" on public.profiles;
create policy "profiles: read own" on public.profiles for select to authenticated using (auth.uid() = id);

drop policy if exists "profiles: update own" on public.profiles;
create policy "profiles: update own" on public.profiles for update to authenticated
  using (auth.uid() = id) with check (auth.uid() = id);

drop policy if exists "profiles: admin read all" on public.profiles;
create policy "profiles: admin read all" on public.profiles for select to authenticated
  using (exists (select 1 from public.profiles p where p.id = auth.uid() and p.role = 'admin'));

create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  insert into public.profiles (id, email, full_name)
  values (new.id, new.email, coalesce(new.raw_user_meta_data->>'full_name', ''))
  on conflict (id) do nothing;
  return new;
end $$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- ---------- helpers ----------
create or replace function public.is_admin() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.profiles p where p.id = auth.uid() and p.role = 'admin');
$$;
revoke all on function public.is_admin() from public, anon;
grant execute on function public.is_admin() to authenticated;

-- ---------- favorites ----------
create table if not exists public.favorites (
  user_id uuid not null references auth.users(id) on delete cascade,
  product_id text not null check (char_length(product_id) between 1 and 120),
  created_at timestamptz not null default now(),
  primary key (user_id, product_id)
);
alter table public.favorites enable row level security;
drop policy if exists "favorites: own all" on public.favorites;
create policy "favorites: own all" on public.favorites for all to authenticated
  using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- ---------- contact messages ----------
create table if not exists public.contact_messages (
  id bigserial primary key,
  name text not null check (char_length(name) between 1 and 80),
  email text not null check (char_length(email) between 5 and 120),
  topic text check (topic in ('correction','suggestion','bug','collab','other')),
  page_url text check (char_length(page_url) <= 300),
  message text not null check (char_length(message) between 10 and 4000),
  status text not null default 'new' check (status in ('new','read','replied','spam')),
  created_at timestamptz not null default now()
);
alter table public.contact_messages enable row level security;
drop policy if exists "contact: anyone insert" on public.contact_messages;
create policy "contact: anyone insert" on public.contact_messages for insert to anon, authenticated with check (true);
drop policy if exists "contact: admin read" on public.contact_messages;
create policy "contact: admin read" on public.contact_messages for select to authenticated using (public.is_admin());
drop policy if exists "contact: admin update" on public.contact_messages;
create policy "contact: admin update" on public.contact_messages for update to authenticated
  using (public.is_admin()) with check (public.is_admin());

create or replace function public.contact_rate_limit() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  if (select count(*) from public.contact_messages m
      where m.email = new.email and m.created_at > now() - interval '1 hour') >= 5 then
    raise exception 'rate limit: too many messages from this email';
  end if;
  return new;
end $$;
drop trigger if exists contact_rate_limit_trg on public.contact_messages;
create trigger contact_rate_limit_trg before insert on public.contact_messages
  for each row execute function public.contact_rate_limit();

-- ---------- products (admin-managed, synced to the static site) ----------
create table if not exists public.products (
  id text primary key,
  slug text not null unique,
  name text not null,
  brand text,
  model text,
  category text,
  summary text,
  specs jsonb not null default '{}'::jsonb,
  specs_short text[] not null default '{}',
  pros text[] not null default '{}',
  cons text[] not null default '{}',
  best_for text,
  watch_out text,
  sources jsonb not null default '[]'::jsonb,
  image text,
  tags text[] not null default '{}',
  published boolean not null default false,
  updated_at timestamptz not null default now(),
  created_at timestamptz not null default now()
);
alter table public.products enable row level security;
drop policy if exists "products: public read published" on public.products;
create policy "products: public read published" on public.products for select to anon, authenticated using (published = true);
drop policy if exists "products: admin all" on public.products;
create policy "products: admin all" on public.products for all to authenticated
  using (public.is_admin()) with check (public.is_admin());

-- ---------- site settings ----------
create table if not exists public.site_settings (
  key text primary key,
  value jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);
alter table public.site_settings enable row level security;
drop policy if exists "settings: public read" on public.site_settings;
create policy "settings: public read" on public.site_settings for select to anon, authenticated using (true);
drop policy if exists "settings: admin write" on public.site_settings;
create policy "settings: admin write" on public.site_settings for all to authenticated
  using (public.is_admin()) with check (public.is_admin());

-- ---------- self-service account deletion ----------
create or replace function public.delete_own_account() returns void
language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'not authenticated'; end if;
  delete from auth.users where id = auth.uid();
end $$;
revoke all on function public.delete_own_account() from public, anon;
grant execute on function public.delete_own_account() to authenticated;

-- ---------- indexes ----------
create index if not exists favorites_user_idx on public.favorites (user_id);
create index if not exists contact_created_idx on public.contact_messages (created_at desc);
create index if not exists products_category_idx on public.products (category) where published;

-- ---------- fix: admin read policy must use the security-definer helper ----------
-- (a policy on public.profiles that queries public.profiles recurses; is_admin() runs as owner)
drop policy if exists "profiles: admin read all" on public.profiles;
create policy "profiles: admin read all" on public.profiles for select to authenticated using (public.is_admin());
