import httpx
from app.config import settings

async def explain_with_qwen(old_text: str, new_text: str):
    if not settings.ollama_enabled:
        return None
    prompt = f'''Compare these two policy clauses. Return concise JSON with keys:
meaning_changed (boolean), explanation (string), affected_groups (array of strings),
recommended_action (string), uncertainty (string).
Do not invent facts. If context is insufficient, state uncertainty.
OLD CLAUSE: {old_text}
NEW CLAUSE: {new_text}'''
    try:
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(
                f"{settings.ollama_url}/api/chat",
                json={"model": settings.ollama_model,
                      "messages": [{"role": "user", "content": prompt}],
                      "stream": False, "format": "json"}
            )
            response.raise_for_status()
            return response.json().get("message", {}).get("content")
    except Exception as exc:
        return {"error": f"Local Qwen unavailable: {exc}"}
