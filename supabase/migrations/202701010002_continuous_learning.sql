-- Durable, reviewable learning records. Payloads must be redacted before insertion.
create table if not exists learning_events (
  id uuid primary key default gen_random_uuid(),
  actor_id uuid,
  channel text not null default 'web',
  project_id text,
  task_id text,
  event_type text not null,
  redacted_summary text not null,
  tool_name text,
  outcome text,
  error_class text,
  created_at timestamptz not null default now(),
  retention_until timestamptz
);
create index if not exists idx_learning_events_created on learning_events(created_at desc);
create index if not exists idx_learning_events_actor on learning_events(actor_id, created_at desc);

create table if not exists knowledge_candidates (
  id uuid primary key default gen_random_uuid(),
  category text not null,
  title text not null,
  candidate_text text not null,
  source_event_ids uuid[] not null default '{}',
  confidence numeric(4,3),
  risk_level text not null default 'low' check (risk_level in ('low','medium','high')),
  status text not null default 'candidate' check (status in ('candidate','testing','needs_review','approved','rejected','published','rolled_back')),
  validation_summary jsonb not null default '{}'::jsonb,
  reviewer_id uuid,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists idx_knowledge_candidates_status on knowledge_candidates(status, created_at desc);

create table if not exists skill_versions (
  id uuid primary key default gen_random_uuid(),
  skill_id text not null,
  version text not null,
  content_path text not null,
  checksum text not null,
  tests jsonb not null default '{}'::jsonb,
  status text not null default 'candidate' check (status in ('candidate','approved','published','disabled','rolled_back')),
  promoted_by uuid,
  promoted_at timestamptz,
  created_at timestamptz not null default now(),
  unique(skill_id, version)
);

create table if not exists learning_evaluations (
  id uuid primary key default gen_random_uuid(),
  candidate_id uuid references knowledge_candidates(id) on delete cascade,
  suite text not null,
  baseline_score numeric(8,4),
  candidate_score numeric(8,4),
  regressions jsonb not null default '[]'::jsonb,
  run_artifact text,
  passed boolean not null default false,
  created_at timestamptz not null default now()
);

create table if not exists learning_audit (
  id uuid primary key default gen_random_uuid(),
  actor_id uuid,
  action text not null,
  target_id text not null,
  before_hash text,
  after_hash text,
  decision text,
  created_at timestamptz not null default now()
);

alter table learning_events enable row level security;
alter table knowledge_candidates enable row level security;
alter table skill_versions enable row level security;
alter table learning_evaluations enable row level security;
alter table learning_audit enable row level security;
-- No browser policies are created. Access is through server endpoints after authorization.
