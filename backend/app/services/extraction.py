from pathlib import Path
import re
import fitz

def clean_text(text: str) -> str:
    text = text.replace("\u00ad", "")
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "", text)
    lines = [re.sub(r"\s+", " ", x).strip() for x in text.splitlines()]
    lines = [x for x in lines if x]
    # Remove common page-number-only lines; preserve substantive text.
    lines = [x for x in lines if not re.fullmatch(r"(page\s+)?\d+(\s+of\s+\d+)?", x, re.I)]
    return "\n".join(lines)

def extract_document(path: str) -> list[dict]:
    suffix = Path(path).suffix.lower()
    if suffix == ".txt":
        raw = Path(path).read_text(encoding="utf-8", errors="replace")
        return [{"page": 1, "text": clean_text(raw)}]
    if suffix != ".pdf":
        raise ValueError("Only PDF and TXT files are supported in this build.")
    doc = fitz.open(path)
    pages = []
    for index, page in enumerate(doc):
        text = clean_text(page.get_text("text", sort=True))
        if text:
            pages.append({"page": index + 1, "text": text})
    if not pages:
        raise ValueError("No selectable text found. This may be a scanned PDF; OCR support is required.")
    return pages

def segment_clauses(pages: list[dict], prefix: str) -> list[dict]:
    clauses = []
    current = None
    counter = 0
    heading = re.compile(
        r"^\s*((?:section|article|clause)\s+[\w.-]+|"
        r"\d+(?:\.\d+){0,5}[.)]?(?:\s+|$)|"
        r"\([a-zA-Z0-9]+\)\s+)(.*)$", re.I
    )
    for page in pages:
        for raw_line in page["text"].splitlines():
            line = raw_line.strip()
            if not line:
                continue
            match = heading.match(line)
            if match and len(line) < 260:
                if current and current["text"].strip():
                    clauses.append(current)
                counter += 1
                label = (match.group(1) or "").strip().rstrip(".")
                remainder = (match.group(2) or "").strip()
                current = {
                    "clause_id": label if label else f"{prefix}-{counter}",
                    "heading": remainder[:120],
                    "text": (remainder or line).strip(),
                    "page": page["page"],
                    "section_path": label
                }
            else:
                if current is None:
                    counter += 1
                    current = {
                        "clause_id": f"{prefix}-{counter}",
                        "heading": "",
                        "text": line,
                        "page": page["page"],
                        "section_path": ""
                    }
                else:
                    current["text"] += " " + line
    if current and current["text"].strip():
        clauses.append(current)
    # Merge tiny fragments into the previous clause to avoid excessive fragmentation.
    merged = []
    for item in clauses:
        if merged and len(item["text"]) < 35 and not re.match(r"^(section|article|clause|\d)", item["clause_id"], re.I):
            merged[-1]["text"] += " " + item["text"]
        else:
            merged.append(item)
    return merged
