package report

import (
	"encoding/csv"
	"io"
	"strconv"
	"time"
)

type Line struct {
	At     time.Time
	Amount int64
}

// WriteStatement writes one account's settled entries for a month as CSV.
func WriteStatement(w io.Writer, lines []Line) error {
	cw := csv.NewWriter(w)
	if err := cw.Write([]string{"settled_at", "amount"}); err != nil {
		return err
	}
	for _, l := range lines {
		if err := cw.Write([]string{l.At.Format(time.RFC3339), strconv.FormatInt(l.Amount, 10)}); err != nil {
			return err
		}
	}
	cw.Flush()
	return cw.Error()
}
