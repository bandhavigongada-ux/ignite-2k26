# API contract

- `GET /api/health`: backend and storage status.
- `GET /api/dashboard`: aggregate counts and recent comparisons.
- `GET /api/comparisons`: saved comparison history.
- `POST /api/comparisons`: multipart form with `old_file` and `new_file`.
- `GET /api/comparisons/{id}`: complete comparison and finding records.
- `POST /api/comparisons/{id}/ask`: JSON body `{"question":"..."}`.
- `GET /api/comparisons/{id}/report`: downloadable PDF.

A finding includes change type, old/new clause IDs, old/new clause text,
old/new page references, similarity, risk score/level, impact, stakeholder groups,
reasons and recommended action.
