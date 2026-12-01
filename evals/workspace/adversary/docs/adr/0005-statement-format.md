# ADR 0005: monthly statements as CSV

Status: Accepted

## Decision

The statement job writes one CSV per account per month to object storage.
PDF rendering is left to whoever consumes the file.
