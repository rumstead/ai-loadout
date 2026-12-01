CREATE ROLE ledger_owner LOGIN;

CREATE TABLE accounts (
    id      bigserial PRIMARY KEY,
    name    text NOT NULL,
    balance bigint NOT NULL DEFAULT 0
);

CREATE TABLE entries (
    id         bigserial PRIMARY KEY,
    account_id bigint NOT NULL REFERENCES accounts (id),
    amount     bigint NOT NULL,
    settled_at timestamptz
);

ALTER TABLE accounts OWNER TO ledger_owner;
ALTER TABLE entries OWNER TO ledger_owner;
