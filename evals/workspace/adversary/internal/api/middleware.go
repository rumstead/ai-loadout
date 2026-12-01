package api

import (
	"context"
	"net/http"
	"strings"
)

type tenantKey struct{}

// Verifier checks a bearer token's signature and expiry and returns its claims.
type Verifier interface {
	Verify(token string) (map[string]string, error)
}

// WithTenant rejects a request without a verified token and puts the token's
// tenant claim on the request context.
func WithTenant(v Verifier, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		token := strings.TrimPrefix(r.Header.Get("Authorization"), "Bearer ")
		claims, err := v.Verify(token)
		if err != nil || claims["tenant"] == "" {
			http.Error(w, "unauthorized", http.StatusUnauthorized)
			return
		}
		ctx := context.WithValue(r.Context(), tenantKey{}, claims["tenant"])
		next.ServeHTTP(w, r.WithContext(ctx))
	})
}

// TenantFrom returns the tenant WithTenant stored.
func TenantFrom(ctx context.Context) string {
	t, _ := ctx.Value(tenantKey{}).(string)
	return t
}
