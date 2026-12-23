# Four-person team workflow

- Member 1: PDF extraction, cleanup, OCR fallback and clause segmentation.
- Member 2: semantic embeddings, clause alignment, matching thresholds and evaluation.
- Member 3: rule engine, Qwen integration, impact analysis and RAG.
- Member 4: React UI, side-by-side comparison, charts and report experience.

Integration contract:
- All backend API changes must be documented in `api-contract.md`.
- Work on feature branches and merge through `dev`.
- Do not commit uploads, database files, model weights, `.env` or reports.
- Test the full upload → compare → inspect → ask → export workflow before merging to `main`.
