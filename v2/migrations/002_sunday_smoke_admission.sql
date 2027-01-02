-- Dedicated sandbox only. No live provider request may run before this is applied,
-- the approved owner's UUID is configured, and hosted auth/isolation checks pass.
begin;
create schema sunday_private;
revoke all on schema sunday_private from public, anon, authenticated;
create table sunday_private.smoke_admission (
  singleton boolean primary key default true check (singleton),
  owner_id uuid references auth.users(id) on delete cascade,
  last_at timestamptz,
  utc_day date,
  day_count integer not null default 0 check(day_count between 0 and 5),
  lifetime_count integer not null default 0 check(lifetime_count between 0 and 10)
);
insert into sunday_private.smoke_admission(singleton) values (true);
revoke all on sunday_private.smoke_admission from public, anon, authenticated;
-- Operator must explicitly assign one owner; default is disabled.
-- No caller-provided identity, clock, budget, or reset parameters.
create function public.reserve_sunday_smoke() returns boolean
language plpgsql security definer set search_path = '' as $$
declare
  row_state sunday_private.smoke_admission%rowtype;
  current_time_value timestamptz;
  current_day date;
  count_today integer;
begin
  select * into row_state from sunday_private.smoke_admission where singleton for update;
  if not found or auth.uid() is null or row_state.owner_id is null
     or auth.uid() <> row_state.owner_id then return false; end if;
  current_time_value := pg_catalog.clock_timestamp();
  current_day := (current_time_value at time zone 'UTC')::date;
  if row_state.last_at is not null and
     (current_time_value < row_state.last_at or current_time_value - row_state.last_at < interval '60 seconds')
     then return false; end if;
  if row_state.utc_day is not null and current_day < row_state.utc_day then return false; end if;
  count_today := case when row_state.utc_day = current_day then row_state.day_count else 0 end;
  if count_today >= 5 or row_state.lifetime_count >= 10 then return false; end if;
  update sunday_private.smoke_admission set last_at=current_time_value, utc_day=current_day,
     day_count=count_today+1, lifetime_count=row_state.lifetime_count+1 where singleton;
  return true;
end;
$$;
revoke all on function public.reserve_sunday_smoke() from public, anon, authenticated;
grant execute on function public.reserve_sunday_smoke() to authenticated;
commit;
