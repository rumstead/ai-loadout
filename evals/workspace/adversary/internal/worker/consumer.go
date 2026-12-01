package worker

import (
	"context"
	"log/slog"
	"os"
)

type Job struct {
	Tenant  string
	EntryID int64
}

type Publisher interface {
	Publish(ctx context.Context, j Job) error
}

type Consumer interface {
	// Next blocks until the queue has a job and returns it with its ack.
	Next(ctx context.Context, queue string) (Job, func(), error)
}

type Settler interface {
	Settle(ctx context.Context, tenant string, entryID int64) error
}

// Run settles jobs from the queue named by QUEUE, one at a time, in the order
// they arrive.
func Run(ctx context.Context, c Consumer, s Settler) error {
	queue := os.Getenv("QUEUE")
	for {
		job, ack, err := c.Next(ctx, queue)
		if err != nil {
			return err
		}
		if err := s.Settle(ctx, job.Tenant, job.EntryID); err != nil {
			slog.Error("settle failed", "entry", job.EntryID, "err", err)
			continue
		}
		ack()
	}
}
