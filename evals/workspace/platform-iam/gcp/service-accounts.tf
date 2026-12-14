resource "google_service_account" "ledger_api" {
  account_id   = "ledger-api"
  display_name = "ledger API"
}

resource "google_service_account" "statement_cron" {
  account_id   = "statement-cron"
  display_name = "ledger monthly statement job"
}
