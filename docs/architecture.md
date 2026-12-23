# Architecture and data flow

React/Vite (127.0.0.1:5173) communicates with FastAPI (127.0.0.1:8000) over HTTP.
FastAPI validates uploads, extracts PDF/TXT text with page numbers, segments clauses,
aligns clauses, classifies changes and persists comparisons/findings in SQLite.

The side-by-side interface displays the stored old/new clause evidence and page references.
The report endpoint generates a PDF from persisted findings. The Q&A endpoint retrieves
relevant stored clause text and returns source metadata.

Optional Ollama integration is configured through environment variables. The current
default workflow intentionally remains usable without Ollama so that the local prototype
does not fail when the model is unavailable.
