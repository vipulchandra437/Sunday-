-- CANDIDATE ONLY: run solely in an approved isolated Supabase project.
-- No auth account or hosted database has been created. No raw text or secret storage.
begin;
create table public.sunday_preferences (
  owner_id uuid not null references auth.users(id) on delete cascade,
  key text not null,
  value text not null,
  primary key (owner_id, key),
  constraint sunday_preference_allowed check (
    (key = 'language' and value in ('en','hi','hinglish')) or
    (key = 'theme' and value in ('light','dark','system'))
  )
);
alter table public.sunday_preferences enable row level security;
alter table public.sunday_preferences force row level security;
revoke all on public.sunday_preferences from public, anon, authenticated;
grant select, insert, update, delete on public.sunday_preferences to authenticated;
create policy sunday_preference_read on public.sunday_preferences for select to authenticated
  using ((select auth.uid()) = owner_id);
create policy sunday_preference_create on public.sunday_preferences for insert to authenticated
  with check ((select auth.uid()) = owner_id);
create policy sunday_preference_update on public.sunday_preferences for update to authenticated
  using ((select auth.uid()) = owner_id) with check ((select auth.uid()) = owner_id);
create policy sunday_preference_delete on public.sunday_preferences for delete to authenticated
  using ((select auth.uid()) = owner_id);
commit;
