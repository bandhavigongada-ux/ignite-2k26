from pathlib import Path
import json, shutil, uuid
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.config import settings
from app.database import Base, engine, get_db
from app.models import Comparison, Finding
from app.schemas import AskRequest
from app.services.extraction import extract_document, segment_clauses
from app.services.comparison import align_and_classify
from app.services.analysis import analyze_finding
from app.services.qa import retrieve_answer
from app.services.reporting import make_report
from app.services.ollama import explain_with_qwen

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="PolicyPulse AI",
    version="1.0.0",
    description="Local-first policy change detection and impact analysis"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in __import__("os").getenv("CORS_ORIGINS", "http://127.0.0.1:5173,http://localhost:5173").split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

def serialize_finding(f):
    return {
        "id": f.id, "type": f.change_type,
        "old_clause_id": f.clause_id_old, "new_clause_id": f.clause_id_new,
        "old_text": f.old_text, "new_text": f.new_text,
        "old_page": f.old_page, "new_page": f.new_page,
        "similarity": f.similarity, "risk_score": f.risk_score,
        "risk_level": f.risk_level, "impact": f.impact,
        "affected_groups": json.loads(f.affected_groups or "[]"),
        "recommendation": f.recommendation,
        "reasons": json.loads(f.reasons or "[]"),
        "semantic_changed": bool(f.semantic_changed)
    }

def serialize_comparison(c, include_findings=True):
    result = {
        "id": c.id, "title": c.title,
        "old_filename": c.old_filename, "new_filename": c.new_filename,
        "created_at": c.created_at.isoformat(),
        "total_clauses": c.total_clauses,
        "counts": {
            "added": c.added_count, "deleted": c.deleted_count,
            "modified": c.modified_count, "moved": c.moved_count,
            "unchanged": c.unchanged_count
        }
    }
    if include_findings:
        result["findings"] = [serialize_finding(f) for f in c.findings]
    return result

@app.get("/api/health")
def health():
    return {"status": "ok", "app": "PolicyPulse AI", "database": "sqlite", "ollama_configured": settings.ollama_enabled}

@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db)):
    comps = db.query(Comparison).order_by(desc(Comparison.created_at)).all()
    return {
        "comparisons": len(comps),
        "total_changes": sum(c.added_count+c.deleted_count+c.modified_count+c.moved_count for c in comps),
        "high_risk": db.query(Finding).filter(Finding.risk_level == "High").count(),
        "recent": [serialize_comparison(c, False) for c in comps[:5]]
    }

@app.get("/api/comparisons")
def list_comparisons(db: Session = Depends(get_db)):
    return [serialize_comparison(c, False) for c in db.query(Comparison).order_by(desc(Comparison.created_at)).all()]

@app.post("/api/comparisons")
async def create_comparison(
    old_file: UploadFile = File(...),
    new_file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    allowed = {".pdf", ".txt"}
    saved = []
    for upload in (old_file, new_file):
        suffix = Path(upload.filename or "").suffix.lower()
        if suffix not in allowed:
            raise HTTPException(400, f"Unsupported file type: {suffix}. Upload PDF or TXT.")
        content = await upload.read()
        if len(content) > settings.max_upload_mb * 1024 * 1024:
            raise HTTPException(413, "File exceeds configured upload limit.")
        if not content:
            raise HTTPException(400, "Uploaded file is empty.")
        name = f"{uuid.uuid4().hex}_{Path(upload.filename).name}"
        destination = Path(settings.upload_dir) / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(content)
        saved.append((str(destination), upload.filename))
    try:
        old_pages = extract_document(saved[0][0])
        new_pages = extract_document(saved[1][0])
        old_clauses = segment_clauses(old_pages, "OLD")
        new_clauses = segment_clauses(new_pages, "NEW")
        if not old_clauses or not new_clauses:
            raise ValueError("Could not identify readable clauses in both documents.")
        results = align_and_classify(old_clauses, new_clauses)
    except Exception as exc:
        raise HTTPException(422, f"Document analysis failed: {exc}")
    comp = Comparison(
        title=f"{Path(saved[0][1]).stem} vs {Path(saved[1][1]).stem}",
        old_filename=saved[0][1], new_filename=saved[1][1],
        total_clauses=len(old_clauses)+len(new_clauses)
    )
    counts = {"added":0,"deleted":0,"modified":0,"moved":0,"unchanged":0}
    for item in results:
        kind = item["type"]
        counts[kind] += 1
        analysis = analyze_finding(item)
        old, new = item.get("old"), item.get("new")
        # Optional local Qwen enrichment: only changed clauses are sent to Ollama.
        # Deterministic rule analysis remains the fallback if Qwen is disabled/unavailable.
        if kind in ("modified", "added", "deleted") and settings.ollama_enabled:
            qwen_result = await explain_with_qwen(
                (old or {}).get("text", ""),
                (new or {}).get("text", "")
            )
            if isinstance(qwen_result, str):
                try:
                    qwen_data = json.loads(qwen_result)
                    if qwen_data.get("explanation"):
                        analysis["impact"] = qwen_data["explanation"]
                    if qwen_data.get("recommended_action"):
                        analysis["recommendation"] = qwen_data["recommended_action"]
                    if qwen_data.get("affected_groups"):
                        analysis["affected_groups"] = qwen_data["affected_groups"]
                    analysis["reasons"].append("Local Qwen explanation added; human verification required.")
                except (json.JSONDecodeError, TypeError):
                    analysis["reasons"].append("Qwen returned an unstructured response; rule-based analysis retained.")
            elif isinstance(qwen_result, dict) and qwen_result.get("error"):
                analysis["reasons"].append(qwen_result["error"])
        comp.findings.append(Finding(
            change_type=kind,
            clause_id_old=(old or {}).get("clause_id",""),
            clause_id_new=(new or {}).get("clause_id",""),
            old_text=(old or {}).get("text",""),
            new_text=(new or {}).get("text",""),
            old_page=(old or {}).get("page",1),
            new_page=(new or {}).get("page",1),
            similarity=round(item["similarity"],4),
            semantic_changed=analysis["semantic_changed"],
            risk_score=analysis["risk_score"],
            risk_level=analysis["risk_level"],
            impact=analysis["impact"],
            affected_groups=json.dumps(analysis["affected_groups"]),
            recommendation=analysis["recommendation"],
            reasons=json.dumps(analysis["reasons"])
        ))
    comp.added_count=counts["added"]
    comp.deleted_count=counts["deleted"]
    comp.modified_count=counts["modified"]
    comp.moved_count=counts["moved"]
    comp.unchanged_count=counts["unchanged"]
    db.add(comp)
    db.commit()
    db.refresh(comp)
    return serialize_comparison(comp)

@app.get("/api/comparisons/{comparison_id}")
def get_comparison(comparison_id: int, db: Session = Depends(get_db)):
    comp = db.get(Comparison, comparison_id)
    if not comp:
        raise HTTPException(404, "Comparison not found.")
    return serialize_comparison(comp)

@app.post("/api/comparisons/{comparison_id}/ask")
def ask_policy(comparison_id: int, request: AskRequest, db: Session = Depends(get_db)):
    comp = db.get(Comparison, comparison_id)
    if not comp:
        raise HTTPException(404, "Comparison not found.")
    return retrieve_answer(request.question, comp.findings)

@app.get("/api/comparisons/{comparison_id}/report")
def download_report(comparison_id: int, db: Session = Depends(get_db)):
    comp = db.get(Comparison, comparison_id)
    if not comp:
        raise HTTPException(404, "Comparison not found.")
    buffer = make_report(comp, comp.findings)
    filename = f"policypulse-report-{comparison_id}.pdf"
    return StreamingResponse(buffer, media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'})
