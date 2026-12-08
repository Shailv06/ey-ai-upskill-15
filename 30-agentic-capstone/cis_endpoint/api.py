import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

upskill_root = Path(__file__).resolve().parents[2]
cis_project_root = upskill_root / "17-capstone-part-1" / "cis-basic"
if not cis_project_root.is_dir():
    raise RuntimeError(f"CIS assistant project not found: {cis_project_root}")

sys.path.insert(0, str(cis_project_root))

from assistants.policy_agent_enhanced import build_assistant

app = FastAPI(title="CIS Policy Intelligence API", version="1.0.0")
assistant = build_assistant()


class QueryRequest(BaseModel):
    query: str = Field(min_length=1)


class QueryResponse(BaseModel):
    answer: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "cis-policy-api"}


@app.post("/ask", response_model=QueryResponse)
def ask_assistant(request: QueryRequest) -> QueryResponse:
    query = request.query.strip()
    if not query:
        raise HTTPException(status_code=422, detail="Query cannot be blank")

    result = assistant(query)
    answer = result.get("answer")
    if not isinstance(answer, str) or not answer.strip():
        raise HTTPException(
            status_code=502,
            detail="CIS assistant returned no answer",
        )

    return QueryResponse(answer=answer)
