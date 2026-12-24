-- LUMEN CAD Supabase tenant-isolation foundation
-- Apply only to a dedicated Supabase project after reviewing the deployment plan.
-- This migration does not migrate the existing local SQLite workspace.
begin;

create extension if not exists pgcrypto;

create table if not exists public.profiles (
  user_id uuid primary key references auth.users(id) on delete cascade,
  display_name text not null default '',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.projects (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete cascade,
  project_name text not null check (char_length(btrim(project_name)) between 1 and 120),
  description text not null default '' check (char_length(description) <= 2000),
  status text not null default 'draft'
    check (status in ('draft', 'in_review', 'customer_accepted', 'archived')),
  revision integer not null default 1 check (revision >= 1),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists projects_owner_updated_idx
  on public.projects(owner_id, updated_at desc);

create table if not exists public.project_events (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references public.projects(id) on delete cascade,
  owner_id uuid not null references auth.users(id) on delete cascade,
  project_revision integer not null check (project_revision >= 1),
  event_type text not null check (event_type in ('created', 'updated')),
  event_data jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now()
);

create index if not exists project_events_owner_project_idx
  on public.project_events(owner_id, project_id, project_revision);

create or replace function public.set_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

drop trigger if exists profiles_set_updated_at on public.profiles;
create trigger profiles_set_updated_at before update on public.profiles
for each row execute function public.set_updated_at();

drop trigger if exists projects_set_updated_at on public.projects;
create trigger projects_set_updated_at before update on public.projects
for each row execute function public.set_updated_at();

alter table public.profiles enable row level security;
alter table public.projects enable row level security;
alter table public.project_events enable row level security;

drop policy if exists "profile_select_self" on public.profiles;
create policy "profile_select_self" on public.profiles
for select to authenticated using (user_id = (select auth.uid()));

drop policy if exists "profile_insert_self" on public.profiles;
create policy "profile_insert_self" on public.profiles
for insert to authenticated with check (user_id = (select auth.uid()));

drop policy if exists "profile_update_self" on public.profiles;
create policy "profile_update_self" on public.profiles
for update to authenticated
using (user_id = (select auth.uid()))
with check (user_id = (select auth.uid()));

drop policy if exists "projects_select_own" on public.projects;
create policy "projects_select_own" on public.projects
for select to authenticated using (owner_id = (select auth.uid()));

drop policy if exists "projects_insert_own" on public.projects;
create policy "projects_insert_own" on public.projects
for insert to authenticated with check (owner_id = (select auth.uid()));

drop policy if exists "projects_update_own" on public.projects;
create policy "projects_update_own" on public.projects
for update to authenticated
using (owner_id = (select auth.uid()))
with check (owner_id = (select auth.uid()));

drop policy if exists "projects_delete_own" on public.projects;
create policy "projects_delete_own" on public.projects
for delete to authenticated using (owner_id = (select auth.uid()));

drop policy if exists "project_events_select_own" on public.project_events;
create policy "project_events_select_own" on public.project_events
for select to authenticated using (
  owner_id = (select auth.uid())
  and exists (
    select 1 from public.projects p
    where p.id = project_events.project_id
      and p.owner_id = (select auth.uid())
  )
);

drop policy if exists "project_events_insert_own" on public.project_events;
create policy "project_events_insert_own" on public.project_events
for insert to authenticated with check (
  owner_id = (select auth.uid())
  and exists (
    select 1 from public.projects p
    where p.id = project_events.project_id
      and p.owner_id = (select auth.uid())
  )
);

-- Automatically create immutable project history rows for inserts and updates.
create or replace function public.record_project_event()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  insert into public.project_events
    (project_id, owner_id, project_revision, event_type, event_data)
  values
    (new.id, new.owner_id, new.revision,
     case when tg_op = 'INSERT' then 'created' else 'updated' end,
     jsonb_build_object(
       'project_name', new.project_name,
       'status', new.status,
       'revision', new.revision
     ));
  return new;
end;$$
;

drop trigger if exists projects_record_event on public.projects;
create trigger projects_record_event
after insert or update on public.projects
for each row execute function public.record_project_event();

-- A private bucket is created explicitly. No public read policy is added.
insert into storage.buckets (id, name, public, file_size_limit)
values ('lumen-cad-private', 'lumen-cad-private', false, 104857600)
on conflict (id) do update set public = false, file_size_limit = excluded.file_size_limit;

drop policy if exists "lumen_objects_select_own" on storage.objects;
create policy "lumen_objects_select_own" on storage.objects
for select to authenticated using (
  bucket_id = 'lumen-cad-private'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);

drop policy if exists "lumen_objects_insert_own" on storage.objects;
create policy "lumen_objects_insert_own" on storage.objects
for insert to authenticated with check (
  bucket_id = 'lumen-cad-private'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);

drop policy if exists "lumen_objects_update_own" on storage.objects;
create policy "lumen_objects_update_own" on storage.objects
for update to authenticated
using (
  bucket_id = 'lumen-cad-private'
  and (storage.foldername(name))[1] = (select auth.uid())::text
)
with check (
  bucket_id = 'lumen-cad-private'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);

drop policy if exists "lumen_objects_delete_own" on storage.objects;
create policy "lumen_objects_delete_own" on storage.objects
for delete to authenticated using (
  bucket_id = 'lumen-cad-private'
  and (storage.foldername(name))[1] = (select auth.uid())::text
);

commit;
