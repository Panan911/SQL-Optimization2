import httpx
import os
import json
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GLM_API_KEY")
API_BASE = os.getenv("GLM_API_BASE", "https://open.bigmodel.cn/api/paas/v4")
MODEL = os.getenv("GLM_MODEL", "glm-5")


def stream_chat(user_content: str, system_prompt: str = ""):
    """调用 GLM API，返回流式响应"""
    url = f"{API_BASE}/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_content})

    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": True
    }

    try:
        with httpx.stream("POST", url, json=payload, headers=headers, timeout=120) as r:
            for chunk in r.iter_text():
                if not chunk or chunk.strip() == "":
                    continue
                
                if chunk.strip() == "data: [DONE]":
                    break
                
                if chunk.startswith("data: "):
                    data = chunk[6:]
                    try:
                        parsed = json.loads(data)
                        content = parsed.get("choices", [{}])[0].get("delta", {}).get("content", "")
                        if content:
                            yield content
                    except (json.JSONDecodeError, KeyError, IndexError):
                        continue
    except Exception as e:
        yield f"[ERROR: {str(e)}]"
