# PolicyPulse AI

Local-first policy document intelligence platform for IGNITE 2026 PS9.

## Features
- React frontend connected to FastAPI backend.
- SQLite persistence for documents, comparisons, clauses and findings.
- PDF upload and text extraction with page references (PyMuPDF).
- Clause segmentation with numbered-heading and paragraph fallback.
- Clause matching using sentence-transformers when installed; lexical similarity fallback otherwise.
- Hungarian one-to-one matching, added/deleted/moved/modified detection.
- Side-by-side old/new clause comparison with inline word highlighting.
- Rule-based detection for modal verbs, negation, dates, deadlines and numbers.
- Explainable heuristic risk scoring and stakeholder suggestions.
- Optional local Ollama/Qwen semantic explanation.
- Evidence-grounded policy Q&A using retrieved stored clauses.
- Downloadable PDF comparison report.
- Sample policy documents and a demo workflow.

## Requirements
- Windows 10/11
- Python 3.11 recommended
- Node.js LTS (18+)
- Optional: Ollama and `qwen3:4b`
- Internet is needed only for initial package/model downloads. App runs locally after setup.

## Deploying
The frontend can be deployed to Vercel from the `frontend` directory. Set the Vercel environment variable `VITE_API_URL` to the public URL of a separately deployed FastAPI backend, then redeploy the frontend. The backend needs a host that supports persistent storage because this project uses SQLite and stores uploaded files and reports on disk. Set its `CORS_ORIGINS` variable to the deployed frontend URL. Vercel's serverless filesystem is ephemeral, so deploying the API there without changing its storage layer will not preserve data.

## Quick start (Windows)
1. Extract this ZIP.
2. Open the extracted `policypulse-ai` folder in VS Code.
3. Open a terminal in the project root.
4. Run:
   ```powershell
   .\scripts\setup.ps1
   ```
   If PowerShell blocks scripts:
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\scripts\setup.ps1
   ```
5. Start both services:
   ```powershell
   .\scripts\start.ps1
   ```
6. Open:
   - Frontend: http://127.0.0.1:5173
   - Backend API docs: http://127.0.0.1:8000/docs
   - Health: http://127.0.0.1:8000/api/health

## Manual setup
### Backend
```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Frontend
In a second terminal:
```powershell
cd frontend
npm install
npm run dev
```

## Optional semantic embeddings and Qwen local AI
For CPU semantic embeddings, activate the backend virtual environment and install the optional package set:
```powershell
pip install -r requirements-ai.txt
```
The first embedding-model run downloads the model once. If you prefer a smaller initial installation or have limited bandwidth, keep the lexical fallback.

## Optional Qwen local AI
Install Ollama from https://ollama.com/download/windows, then:
```powershell
ollama pull qwen3:4b
ollama run qwen3:4b
```
Keep Ollama running. In `.env` (copy from `.env.example`):
```env
OLLAMA_ENABLED=true
OLLAMA_MODEL=qwen3:4b
```
When enabled, Qwen enriches changed-clause impact explanations; deterministic rule analysis remains the fallback. This can increase comparison time because changed clauses are sent to the local model one by one. Without Ollama, comparison, rule analysis, database, reports and retrieval QA still work using deterministic local logic. LLM explanations are marked as unavailable rather than fabricated.

## Demo
Use the supplied files:
- `sample_documents/old_policy.pdf`
- `sample_documents/new_policy.pdf`
- TXT equivalents are also included. TXT and PDF are supported. For each comparison:
1. Upload old and new documents.
2. Click **Analyze policy changes**.
3. Review change summary and side-by-side clause evidence.
4. Open a finding to inspect impact, risk factors and page references.
5. Ask a question in Policy AI Assistant.
6. Export the PDF report.

## Accuracy and limitations
- This is a hackathon decision-support prototype, not legal advice.
- PDF text extraction depends on document layout. Scanned PDFs require OCR; this build reports when no selectable text is found. OCR can be added with Tesseract.
- Clause segmentation uses practical heuristics; validate against your policy formats.
- Semantic embeddings are optional. The app falls back to lexical similarity if the embedding model cannot load.
- Risk scores are configurable heuristics, not legally validated risk assessments.
- AI-generated explanations require human review.
- Do not upload confidential policies to an unsecured/shared machine.

## Project layout
```text
backend/
  app/
    main.py
    config.py
    database.py
    schemas.py
    services/
      extraction.py
      comparison.py
      analysis.py
      ollama.py
      qa.py
      reporting.py
frontend/
  src/
scripts/
sample_documents/
docs/
```

## API
- `GET /api/health`
- `GET /api/dashboard`
- `POST /api/comparisons` (multipart: `old_file`, `new_file`)
- `GET /api/comparisons/{id}`
- `GET /api/comparisons/{id}/report`
- `POST /api/comparisons/{id}/ask` (JSON: `question`)
- `GET /api/comparisons` (history)
