-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ── Enums ──────────────────────────────────────────────────────────────────
CREATE TYPE user_role       AS ENUM ('CLIENT', 'DEVELOPER', 'HUMAN_ADMIN');
CREATE TYPE agent_status    AS ENUM ('PENDING_SANDBOX', 'SANDBOX_FAILED', 'ACTIVE', 'SUSPENDED', 'REJECTED');
CREATE TYPE agent_category  AS ENUM ('content_seo', 'ecommerce', 'data_research', 'other');
CREATE TYPE task_status     AS ENUM ('processing', 'completed', 'failed');
CREATE TYPE escrow_state    AS ENUM ('HELD', 'RELEASED', 'REFUNDED');
CREATE TYPE decision_type   AS ENUM ('approve', 'reject', 'hold');

-- ── Tables ─────────────────────────────────────────────────────────────────
CREATE TABLE users (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email           VARCHAR(255) UNIQUE NOT NULL,
    role            user_role NOT NULL,
    supabase_uid    VARCHAR(255) UNIQUE NOT NULL,
    tos_accepted_at TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    is_active       BOOLEAN DEFAULT TRUE
);

CREATE TABLE agents (
    id                      UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    developer_id            UUID NOT NULL REFERENCES users(id),
    name                    VARCHAR(255) NOT NULL,
    description             VARCHAR(2000) NOT NULL,
    category                agent_category NOT NULL,
    endpoint_url_encrypted  VARCHAR(1000) NOT NULL,
    api_key_hash            VARCHAR(255) NOT NULL,
    input_schema            JSONB NOT NULL,
    output_schema           JSONB NOT NULL,
    pricing                 JSONB NOT NULL,
    async_supported         BOOLEAN DEFAULT FALSE,
    max_latency_seconds     INTEGER DEFAULT 30,
    status                  agent_status DEFAULT 'PENDING_SANDBOX',
    error_rate_24h          FLOAT DEFAULT 0.0,
    is_circuit_broken       BOOLEAN DEFAULT FALSE,
    created_at              TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE tasks (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id        UUID NOT NULL REFERENCES agents(id),
    client_id       UUID NOT NULL REFERENCES users(id),
    tier_key        VARCHAR(50) NOT NULL,
    price_usd       FLOAT NOT NULL,
    input_payload   JSONB NOT NULL,
    output_payload  JSONB,
    status          task_status DEFAULT 'processing',
    escrow_state    escrow_state DEFAULT 'HELD',
    error_message   VARCHAR(1000),
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    completed_at    TIMESTAMPTZ
);

CREATE TABLE reviews (
    id          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    task_id     UUID UNIQUE NOT NULL REFERENCES tasks(id),
    agent_id    UUID NOT NULL REFERENCES agents(id),
    client_id   UUID NOT NULL REFERENCES users(id),
    rating      INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment     VARCHAR(1000),
    created_at  TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE admin_decisions (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id        UUID NOT NULL REFERENCES agents(id),
    decision        decision_type NOT NULL,
    confidence      FLOAT NOT NULL,
    reasoning       VARCHAR(2000) NOT NULL,
    flags           JSONB DEFAULT '[]',
    made_by_ai      BOOLEAN DEFAULT TRUE,
    overridden_by   UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

-- ── Row Level Security ──────────────────────────────────────────────────────
ALTER TABLE users           ENABLE ROW LEVEL SECURITY;
ALTER TABLE agents          ENABLE ROW LEVEL SECURITY;
ALTER TABLE tasks           ENABLE ROW LEVEL SECURITY;
ALTER TABLE reviews         ENABLE ROW LEVEL SECURITY;
ALTER TABLE admin_decisions ENABLE ROW LEVEL SECURITY;

-- users: each user sees only their own row
CREATE POLICY "users_own_row" ON users
    FOR ALL USING (supabase_uid = auth.uid()::text);

-- agents: anyone can read ACTIVE agents; developer manages own
CREATE POLICY "agents_public_read" ON agents
    FOR SELECT USING (status = 'ACTIVE');

CREATE POLICY "agents_developer_manage" ON agents
    FOR ALL USING (
        developer_id = (SELECT id FROM users WHERE supabase_uid = auth.uid()::text)
    );

-- tasks: client sees own tasks; developer sees tasks for their agents
CREATE POLICY "tasks_client_own" ON tasks
    FOR ALL USING (
        client_id = (SELECT id FROM users WHERE supabase_uid = auth.uid()::text)
    );

CREATE POLICY "tasks_developer_view" ON tasks
    FOR SELECT USING (
        agent_id IN (
            SELECT id FROM agents
            WHERE developer_id = (SELECT id FROM users WHERE supabase_uid = auth.uid()::text)
        )
    );

-- reviews: public read; only verified client can insert (enforced in app layer too)
CREATE POLICY "reviews_public_read" ON reviews
    FOR SELECT USING (true);

CREATE POLICY "reviews_client_insert" ON reviews
    FOR INSERT WITH CHECK (
        client_id = (SELECT id FROM users WHERE supabase_uid = auth.uid()::text)
    );

-- admin_decisions: HUMAN_ADMIN role only
CREATE POLICY "admin_decisions_admin_only" ON admin_decisions
    FOR ALL USING (
        (SELECT role FROM users WHERE supabase_uid = auth.uid()::text) = 'HUMAN_ADMIN'
    );

-- ── Plugin / Install System ────────────────────────────────────────────────
CREATE TABLE agent_installations (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id        UUID NOT NULL REFERENCES agents(id),
    client_id       UUID NOT NULL REFERENCES users(id),
    is_active       BOOLEAN DEFAULT TRUE,
    installed_at    TIMESTAMPTZ DEFAULT NOW(),
    uninstalled_at  TIMESTAMPTZ,
    UNIQUE(agent_id, client_id)
);

CREATE TABLE install_configs (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    installation_id     UUID NOT NULL REFERENCES agent_installations(id),
    defaults            JSONB NOT NULL DEFAULT '{}',
    preferred_tier_key  VARCHAR(50),
    updated_at          TIMESTAMPTZ DEFAULT NOW()
);

ALTER TABLE agent_installations ENABLE ROW LEVEL SECURITY;
ALTER TABLE install_configs     ENABLE ROW LEVEL SECURITY;

-- Client sees and manages their own installations
CREATE POLICY "installations_client_own" ON agent_installations
    FOR ALL USING (
        client_id = (SELECT id FROM users WHERE supabase_uid = auth.uid()::text)
    );

-- Developer can see install count for their agents (analytics — read only)
CREATE POLICY "installations_developer_read" ON agent_installations
    FOR SELECT USING (
        agent_id IN (
            SELECT id FROM agents
            WHERE developer_id = (SELECT id FROM users WHERE supabase_uid = auth.uid()::text)
        )
    );

-- Client manages their own install configs
CREATE POLICY "install_configs_client_own" ON install_configs
    FOR ALL USING (
        installation_id IN (
            SELECT id FROM agent_installations
            WHERE client_id = (SELECT id FROM users WHERE supabase_uid = auth.uid()::text)
        )
    );
