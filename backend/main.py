import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from glm_client import stream_chat
from prompts import SYSTEM_PROMPT
from preprocessor import preprocess

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    sql: str
    plan: str
    ddl: str = ""


@app.get("/")
def root():
    return {"message": "OceanBase SQL Optimizer API", "status": "running"}


@app.post("/api/analyze")
def analyze(req: AnalyzeRequest):
    cleaned_plan, cleaned_ddl = preprocess(req.plan, req.ddl)

    user_content = f"""### SQL
{req.sql}

### Explain 执行计划
{cleaned_plan}
"""

    if cleaned_ddl:
        user_content += f"""
### 相关 DDL
{cleaned_ddl}
"""

    def generator():
        for chunk in stream_chat(user_content, SYSTEM_PROMPT):
            yield f"data: {chunk}\n\n"

    return StreamingResponse(generator(), media_type="text/event-stream")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
