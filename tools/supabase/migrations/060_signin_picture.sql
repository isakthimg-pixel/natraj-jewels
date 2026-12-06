-- 060: the picture on the sign-in page. The standard one is the drawing in img/signin-art.svg; the owner can
-- put the shop's own picture in its place (People & settings). It is seen before anyone signs in, so it is kept
-- in a public "site" bucket that only the owner can write to, and its path is read through signin_picture().
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('site', 'site', true, 3145728, array['image/jpeg','image/png','image/webp'])
on conflict (id) do update set public = true, file_size_limit = excluded.file_size_limit, allowed_mime_types = excluded.allowed_mime_types;

alter table public.settings add column if not exists signin_picture text not null default '' check (length(signin_picture) <= 200);

create policy "site: owner adds" on storage.objects for insert to authenticated
  with check (bucket_id = 'site' and (select public.is_owner()));
create policy "site: owner changes" on storage.objects for update to authenticated
  using (bucket_id = 'site' and (select public.is_owner()));
create policy "site: owner removes" on storage.objects for delete to authenticated
  using (bucket_id = 'site' and (select public.is_owner()));

create or replace function public.signin_picture() returns text
language sql stable security definer set search_path = '' as
$$ select coalesce((select signin_picture from public.settings where id = 1), '') $$;
revoke all on function public.signin_picture() from public;
grant execute on function public.signin_picture() to anon, authenticated;
