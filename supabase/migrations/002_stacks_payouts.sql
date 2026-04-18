-- Enable uuid extension if not present
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- agent_stacks
CREATE TABLE IF NOT EXISTS agent_stacks (
    id          UUID         PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_id   UUID         NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name        VARCHAR(255) NOT NULL,
    description VARCHAR(500),
    created_at  TIMESTAMPTZ  DEFAULT NOW(),
    updated_at  TIMESTAMPTZ  DEFAULT NOW()
);

-- stack_items
CREATE TABLE IF NOT EXISTS stack_items (
    id            UUID        PRIMARY KEY DEFAULT uuid_generate_v4(),
    stack_id      UUID        NOT NULL REFERENCES agent_stacks(id) ON DELETE CASCADE,
    agent_id      UUID        NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    position      INTEGER     NOT NULL,
    tier_key      VARCHAR(50),
    input_mapping JSONB       DEFAULT '{}',
    UNIQUE(stack_id, position)
);

-- payout_records (Stripe-pluggable, no real money at launch)
CREATE TABLE IF NOT EXISTS payout_records (
    id           UUID    PRIMARY KEY DEFAULT uuid_generate_v4(),
    developer_id UUID    NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    amount_usd   FLOAT   NOT NULL,
    task_ids     JSONB   NOT NULL DEFAULT '[]',
    status       VARCHAR(20) DEFAULT 'PENDING',
    created_at   TIMESTAMPTZ DEFAULT NOW(),
    paid_at      TIMESTAMPTZ
);

-- agent_reports (client report button; UNIQUE prevents duplicate reports per client)
CREATE TABLE IF NOT EXISTS agent_reports (
    id         UUID        PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id   UUID        NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
    client_id  UUID        NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    reason     VARCHAR(500),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(agent_id, client_id)
);

-- Badge columns on agents
ALTER TABLE agents ADD COLUMN IF NOT EXISTS is_verified  BOOLEAN     DEFAULT FALSE;
ALTER TABLE agents ADD COLUMN IF NOT EXISTS verified_at  TIMESTAMPTZ;

-- Row Level Security
ALTER TABLE agent_stacks    ENABLE ROW LEVEL SECURITY;
ALTER TABLE stack_items     ENABLE ROW LEVEL SECURITY;
ALTER TABLE payout_records  ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_reports   ENABLE ROW LEVEL SECURITY;

-- Policies
CREATE POLICY "stacks_client_own" ON agent_stacks FOR ALL
    USING (client_id = (SELECT id FROM users WHERE supabase_uid = auth.uid()::text));

CREATE POLICY "stack_items_client_own" ON stack_items FOR ALL
    USING (
        stack_id IN (
            SELECT id FROM agent_stacks
            WHERE client_id = (SELECT id FROM users WHERE supabase_uid = auth.uid()::text)
        )
    );

CREATE POLICY "payouts_developer_own" ON payout_records FOR SELECT
    USING (developer_id = (SELECT id FROM users WHERE supabase_uid = auth.uid()::text));

CREATE POLICY "reports_client_own" ON agent_reports FOR ALL
    USING (client_id = (SELECT id FROM users WHERE supabase_uid = auth.uid()::text));
