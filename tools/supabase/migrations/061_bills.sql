-- Bills (sales invoices) in the Estimates app, filled in like the shop's printed bill:
-- customer (name, address, mobile), the day's gold and silver rate, the bill number (prefix/number, e.g. NAT27SA/1808),
-- items [{metal, desc, hsn, pcs, gross, net, amount, va}] where the taxable amount of a line = amount + va,
-- SGST and CGST 1.5% each (cut to the paisa, as the shop's bills do), the old gold/silver taken in exchange
-- [{metal, desc, hsn, gross, net, rate, amount}] with its own exchange number, the round off, and what was received.
create table public.bills (
  id uuid primary key default gen_random_uuid(),
  prefix text not null default '' check (length(prefix) <= 20),
  seq integer not null default 0,
  bill_no text generated always as (case when prefix = '' then seq::text else prefix || '/' || seq end) stored,
  bill_date date not null default current_date,
  made_at timestamptz not null default now(),
  customer_name text not null default '' check (length(customer_name) <= 80),
  address text not null default '' check (length(address) <= 300),
  phone text not null default '' check (length(phone) <= 20),
  gold_rate numeric(10,2), gold18_rate numeric(10,2), silver_rate numeric(10,2),
  items jsonb not null default '[]' check (jsonb_typeof(items) = 'array' and jsonb_array_length(items) <= 30),
  exchange jsonb not null default '[]' check (jsonb_typeof(exchange) = 'array' and jsonb_array_length(exchange) <= 15),
  exchange_no integer,
  taxable numeric(12,2) not null default 0,
  sgst numeric(12,2) not null default 0,
  cgst numeric(12,2) not null default 0,
  total numeric(12,2) not null default 0,
  round_off numeric(6,2) not null default 0,
  bill_total numeric(12,2) not null default 0,
  exchange_total numeric(12,2) not null default 0,
  received numeric(12,2) not null default 0,
  pay_mode text not null default 'CASH' check (length(pay_mode) <= 20),
  estimate_id uuid references public.estimates(id) on delete set null,
  cancelled boolean not null default false,
  created_by uuid default auth.uid(),
  created_by_name text not null default '',
  unique (prefix, seq)
);
create index bills_made_at_idx on public.bills (made_at desc);
create index bills_created_by_idx on public.bills (created_by);
create index bills_estimate_idx on public.bills (estimate_id);

-- where the numbering starts, and the shop's GST number (the owner sets them in the app)
alter table public.settings
  add column bill_prefix text not null default 'NAT27SA' check (length(bill_prefix) <= 20),
  add column bill_start integer not null default 1808 check (bill_start > 0),
  add column exchange_start integer not null default 713 check (exchange_start > 0),
  add column gstin text not null default '33ADHPG0128R1ZJ' check (length(gstin) <= 20),
  add column bill_hsn jsonb not null default '{"22k":"71131910","18k":"71131910","silver":"71140000","old_gold":"71081300","old_silver":"71060000"}';

-- numbers, who and when: set here, never by the page
create function public.stamp_bill() returns trigger
language plpgsql security definer set search_path = '' as $$
declare s public.settings;
begin
  if tg_op = 'INSERT' then
    perform pg_advisory_xact_lock(hashtext('natraj-bills'));
    select * into s from public.settings where id = 1;
    new.prefix := coalesce(s.bill_prefix, '');
    new.seq := greatest(coalesce((select max(seq) from public.bills where prefix = new.prefix), 0) + 1, coalesce(s.bill_start, 1));
    new.exchange_no := case when jsonb_array_length(new.exchange) > 0
      then greatest(coalesce((select max(exchange_no) from public.bills), 0) + 1, coalesce(s.exchange_start, 1)) end;
    new.created_by := (select auth.uid()); new.made_at := now();
    new.created_by_name := coalesce((select name from public.profiles where user_id = (select auth.uid())), '');
  else
    new.prefix := old.prefix; new.seq := old.seq; new.created_by := old.created_by; new.created_by_name := old.created_by_name; new.made_at := old.made_at;
    if jsonb_array_length(new.exchange) = 0 then new.exchange_no := old.exchange_no;
    elsif old.exchange_no is not null then new.exchange_no := old.exchange_no;
    else
      perform pg_advisory_xact_lock(hashtext('natraj-bills'));
      select * into s from public.settings where id = 1;
      new.exchange_no := greatest(coalesce((select max(exchange_no) from public.bills), 0) + 1, coalesce(s.exchange_start, 1));
    end if;
    if not (select public.is_owner()) then new.cancelled := old.cancelled; end if;
  end if;
  return new;
end $$;
create trigger bills_stamp before insert or update on public.bills for each row execute function public.stamp_bill();
revoke execute on function public.stamp_bill() from anon, authenticated, public;

alter table public.bills enable row level security;
create policy "estimates app sees bills" on public.bills for select to authenticated using ((select public.can_use('estimates')));
create policy "estimates app makes bills" on public.bills for insert to authenticated with check ((select public.can_use('estimates')));
create policy "maker or owner changes a bill" on public.bills for update to authenticated
  using ((select public.is_owner()) or ((select public.can_use('estimates')) and created_by = (select auth.uid())))
  with check ((select public.can_use('estimates')));
grant select, insert, update on public.bills to authenticated;
create policy "approved device only" on public.bills as restrictive for all to authenticated
  using ((select public.device_ok())) with check ((select public.device_ok()));
revoke all on public.bills from anon;
