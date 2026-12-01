package store

import (
	"context"
	"database/sql"
)

// Store runs every statement in a transaction that has app.tenant set, which
// the row-level security policies read.
type Store struct {
	DB *sql.DB
}

func (s *Store) withTenant(ctx context.Context, tenant string, fn func(*sql.Tx) error) error {
	tx, err := s.DB.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	if _, err := tx.ExecContext(ctx, "SELECT set_config('app.tenant', $1, true)", tenant); err != nil {
		return err
	}
	if err := fn(tx); err != nil {
		return err
	}
	return tx.Commit()
}

// InsertEntry adds an unsettled entry and returns its id.
func (s *Store) InsertEntry(ctx context.Context, tenant string, accountID, amount int64) (int64, error) {
	var id int64
	err := s.withTenant(ctx, tenant, func(tx *sql.Tx) error {
		return tx.QueryRowContext(ctx,
			"INSERT INTO entries (tenant_id, account_id, amount) VALUES ($1, $2, $3) RETURNING id",
			tenant, accountID, amount).Scan(&id)
	})
	return id, err
}

// Settle applies an entry to its account balance.
func (s *Store) Settle(ctx context.Context, tenant string, entryID int64) error {
	return s.withTenant(ctx, tenant, func(tx *sql.Tx) error {
		_, err := tx.ExecContext(ctx, `
			UPDATE accounts a SET balance = a.balance + e.amount
			FROM entries e
			WHERE e.id = $1 AND e.account_id = a.id AND e.settled_at IS NULL`, entryID)
		if err != nil {
			return err
		}
		_, err = tx.ExecContext(ctx, "UPDATE entries SET settled_at = now() WHERE id = $1", entryID)
		return err
	})
}
