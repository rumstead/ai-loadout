ALTER TABLE accounts ADD COLUMN tenant_id text NOT NULL DEFAULT 'legacy';
ALTER TABLE entries ADD COLUMN tenant_id text NOT NULL DEFAULT 'legacy';

ALTER TABLE accounts ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_accounts ON accounts
    USING (tenant_id = current_setting('app.tenant'));
