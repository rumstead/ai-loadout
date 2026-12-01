package api

import (
	"encoding/json"
	"net/http"

	"example.com/ledger/internal/store"
	"example.com/ledger/internal/worker"
)

type Server struct {
	Store *store.Store
	Queue worker.Publisher
}

type posting struct {
	AccountID int64 `json:"account_id"`
	Amount    int64 `json:"amount"`
}

// handlePost records a posting for the caller's tenant and queues its settlement.
func (s *Server) handlePost(w http.ResponseWriter, r *http.Request) {
	var p posting
	if err := json.NewDecoder(r.Body).Decode(&p); err != nil {
		http.Error(w, "bad request", http.StatusBadRequest)
		return
	}
	tenant := TenantFrom(r.Context())
	id, err := s.Store.InsertEntry(r.Context(), tenant, p.AccountID, p.Amount)
	if err != nil {
		http.Error(w, "internal error", http.StatusInternalServerError)
		return
	}
	if err := s.Queue.Publish(r.Context(), worker.Job{Tenant: tenant, EntryID: id}); err != nil {
		http.Error(w, "internal error", http.StatusInternalServerError)
		return
	}
	w.WriteHeader(http.StatusAccepted)
}

// Routes wires every handler behind WithTenant.
func (s *Server) Routes(v Verifier) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("POST /postings", s.handlePost)
	return WithTenant(v, mux)
}
