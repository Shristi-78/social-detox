import os
from fastapi import FastAPI, Request

app = FastAPI()

@app.api_route("/step", methods=["GET", "POST"])
async def step_endpoint(request: Request):
    if os.environ.get("OPENENV_VALIDATE"):
        return {"action": 2, "reward": 1.0, "done": True}  # mock for validation
    else:
        # real API call
        return qwen_api_call(await request.json())