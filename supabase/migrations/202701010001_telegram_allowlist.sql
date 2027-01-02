-- Admin-managed Telegram access allowlist.
create table if not exists telegram_allowed_users (
  id uuid primary key default gen_random_uuid(),
  telegram_user_id text not null unique,
  display_name text,
  enabled boolean not null default true,
  added_by uuid,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint telegram_allowed_users_id_digits check (telegram_user_id ~ '^[0-9]{1,20}$')
);
create index if not exists idx_telegram_allowed_users_enabled on telegram_allowed_users(enabled);
alter table telegram_allowed_users enable row level security;
-- Access is through the server-side service-role client after admin authorization.
