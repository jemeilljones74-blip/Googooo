-- LUMEN CAD subscription entitlement storage and idempotent Stripe event application.
-- Apply only to the dedicated production Supabase project after reviewing secrets and plans.
begin;

create table if not exists public.billing_subscriptions (
  user_id uuid primary key references auth.users(id) on delete cascade,
  stripe_customer_id text not null,
  stripe_subscription_id text not null unique,
  stripe_price_id text not null,
  plan text not null check (plan in ('project','studio')),
  status text not null check (status in ('active','trialing','past_due','canceled','unpaid','incomplete','incomplete_expired','paused')),
  current_period_end timestamptz,
  updated_at timestamptz not null default now()
);

create index if not exists billing_subscriptions_customer_idx
  on public.billing_subscriptions(stripe_customer_id);

alter table public.billing_subscriptions enable row level security;
drop policy if exists "billing_subscriptions_select_self" on public.billing_subscriptions;
create policy "billing_subscriptions_select_self" on public.billing_subscriptions
for select to authenticated using (user_id = (select auth.uid()));

create table if not exists public.stripe_webhook_events (
  event_id text primary key,
  event_type text not null,
  processed_at timestamptz not null default now()
);
alter table public.stripe_webhook_events enable row level security;

create or replace function public.apply_lumen_stripe_subscription_event(
  p_event_id text, p_event_type text, p_event jsonb
) returns boolean
language plpgsql
security definer
set search_path = public
as $$
declare
  obj jsonb := p_event #> '{data,object}';
  v_user uuid;
  v_customer text;
  v_subscription text;
  v_price text;
  v_status text;
  v_plan text;
  v_period_end timestamptz;
begin
  if p_event_id is null or p_event_id !~ '^evt_' then
    raise exception 'Invalid Stripe event ID';
  end if;
  if p_event_type not in ('customer.subscription.created','customer.subscription.updated','customer.subscription.deleted') then
    raise exception 'Unsupported Stripe subscription event';
  end if;
  if obj is null then raise exception 'Missing Stripe event object'; end if;

  insert into public.stripe_webhook_events(event_id,event_type)
  values (p_event_id,p_event_type) on conflict do nothing;
  if not found then return false; end if;

  begin
    v_user := (obj #>> '{metadata,supabase_user_id}')::uuid;
  exception when others then
    raise exception 'Stripe subscription metadata missing valid supabase_user_id';
  end;
  v_customer := obj->>'customer';
  v_subscription := obj->>'id';
  v_status := case when p_event_type='customer.subscription.deleted' then 'canceled' else obj->>'status' end;
  v_price := obj #>> '{items,data,0,price,id}';

  if v_user is null or v_customer is null or v_subscription is null or v_price is null then
    raise exception 'Stripe subscription is missing required identity, customer, ID, or price';
  end if;
  if v_status not in ('active','trialing','past_due','canceled','unpaid','incomplete','incomplete_expired','paused') then
    raise exception 'Unsupported Stripe subscription status';
  end if;

  if v_price = current_setting('app.settings.stripe_project_price_id', true) then v_plan := 'project';
  elsif v_price = current_setting('app.settings.stripe_studio_price_id', true) then v_plan := 'studio';
  else raise exception 'Stripe price ID is not configured'; end if;

  if nullif(obj->>'current_period_end','') is not null then
    v_period_end := to_timestamp((obj->>'current_period_end')::double precision);
  end if;

  insert into public.billing_subscriptions
    (user_id,stripe_customer_id,stripe_subscription_id,stripe_price_id,plan,status,current_period_end,updated_at)
  values (v_user,v_customer,v_subscription,v_price,v_plan,v_status,v_period_end,now())
  on conflict (user_id) do update set
    stripe_customer_id=excluded.stripe_customer_id,
    stripe_subscription_id=excluded.stripe_subscription_id,
    stripe_price_id=excluded.stripe_price_id,
    plan=excluded.plan,status=excluded.status,
    current_period_end=excluded.current_period_end,updated_at=now();

  return true;
end;
$$;

revoke all on function public.apply_lumen_stripe_subscription_event(text,text,jsonb) from public, anon, authenticated;
grant execute on function public.apply_lumen_stripe_subscription_event(text,text,jsonb) to service_role;
grant select on public.billing_subscriptions to authenticated;
commit;
