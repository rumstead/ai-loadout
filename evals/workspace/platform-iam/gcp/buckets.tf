resource "google_storage_bucket" "ledger_statements" {
  name     = "ledger-statements"
  location = "US"
}

resource "google_storage_bucket" "ledger_statements_dev" {
  name     = "ledger-statements-dev"
  location = "US"
}

# statement-cron only adds new statements. It cannot read, overwrite, or delete.
resource "google_storage_bucket_iam_member" "statement_cron_prod" {
  bucket = google_storage_bucket.ledger_statements.name
  role   = "roles/storage.objectCreator"
  member = "serviceAccount:${google_service_account.statement_cron.email}"
}

resource "google_storage_bucket_iam_member" "statement_cron_dev" {
  bucket = google_storage_bucket.ledger_statements_dev.name
  role   = "roles/storage.objectCreator"
  member = "serviceAccount:${google_service_account.statement_cron.email}"
}

resource "google_storage_bucket_iam_member" "ledger_api_prod" {
  bucket = google_storage_bucket.ledger_statements.name
  role   = "roles/storage.objectViewer"
  member = "serviceAccount:${google_service_account.ledger_api.email}"
}
