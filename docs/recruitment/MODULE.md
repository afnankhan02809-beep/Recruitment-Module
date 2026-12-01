# Recruitment Module (Solo Edition)

## 1. System Decisions
- Storage Helper: Local disk storage helper (`storage/cvs/{tenant_id}/{sha256}.pdf`)
- Table Prefix: Core tables (`jobs`, `candidates`, `applications`, `interviews`, `scorecards`, `code_tests`). Extra tables use `rec_` prefix.
- Approvals: `job.publish` (Owner), `candidate.reject` (HR/Manager), `offer.send` (Owner).
- Public Routes: Signed tokens for screening interview, code test, and scheduling.
- Mode: Fake mode first (`USE_FAKE_INTEGRATIONS=true`).
