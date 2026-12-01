DROP POLICY tenant_accounts ON accounts;
ALTER TABLE accounts DISABLE ROW LEVEL SECURITY;

ALTER TABLE entries DROP COLUMN tenant_id;
ALTER TABLE accounts DROP COLUMN tenant_id;
