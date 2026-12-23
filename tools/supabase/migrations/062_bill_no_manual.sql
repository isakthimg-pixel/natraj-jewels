-- Bill numbers (and exchange numbers) are typed in by hand, to match the shop's own bill book.
-- The bill number is free text (e.g. NAT27SA/1808); two live bills cannot share one (a cancelled bill frees its number).
alter table public.bills add column bill_no_typed text not null default '' check (length(bill_no_typed) <= 30);
update public.bills set bill_no_typed = bill_no;
alter table public.bills drop column bill_no;
alter table public.bills rename column bill_no_typed to bill_no;
alter table public.bills add constraint bills_bill_no_given check (btrim(bill_no) <> '');
alter table public.bills drop constraint if exists bills_prefix_seq_key;
create unique index bills_bill_no_live on public.bills (upper(btrim(bill_no))) where not cancelled;
create index bills_bill_no_idx on public.bills (bill_no);

-- only who and when are set here now; the numbers are as typed
create or replace function public.stamp_bill() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  new.bill_no := upper(btrim(new.bill_no));
  if jsonb_array_length(new.exchange) = 0 then new.exchange_no := null; end if;
  if tg_op = 'INSERT' then
    new.created_by := (select auth.uid()); new.made_at := now();
    new.created_by_name := coalesce((select name from public.profiles where user_id = (select auth.uid())), '');
  else
    new.prefix := old.prefix; new.seq := old.seq; new.created_by := old.created_by; new.created_by_name := old.created_by_name; new.made_at := old.made_at;
    if not (select public.is_owner()) then new.cancelled := old.cancelled; end if;
  end if;
  return new;
end $$;
revoke execute on function public.stamp_bill() from anon, authenticated, public;
