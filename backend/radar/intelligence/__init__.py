"""Evidence-first intelligence domain services for Radar.

Importing this package performs no network access, source discovery, or scheduling.
Provider adapters are explicitly invoked by application services; absent source
validation must remain ADAPTER_REQUIRED/UNVERIFIED rather than being promoted
to a live or continuously available status.

All source and release timestamps are explicit and timezone-aware. Persisted
corrections and state changes are revisioned; unknown evidence remains unknown.
"""
