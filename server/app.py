from fastapi import FastAPI
from pydantic import BaseModel
from environment import SocialMediaDetoxEnv

app = FastAPI()

# Global environment instance
env = None


# ── Request model for step() ────────────────────────────────────────────────
class ActionInput(BaseModel):
    action: int


# ── Health check (required for HF ping) ─────────────────────────────────────
@app.get("/")
def home():
    return {"status": "ok"}


# ── Reset environment ───────────────────────────────────────────────────────
@app.post("/reset")
def reset(task: str = "easy"):
    global env
    env = SocialMediaDetoxEnv(task)
    state = env.reset()

    return {
        "observation": state.model_dump()
    }

# ── Step function ───────────────────────────────────────────────────────────
@app.post("/step")
def step(input: ActionInput):
    global env

    if env is None:
        return {"error": "Call /reset first"}

    state, reward, done, info = env.step(input.action)

    return {
        "observation": state.model_dump(),   
        "reward": float(reward),
        "done": bool(done),
        "info": info if info else {},
    }

# ── Get current state ───────────────────────────────────────────────────────
@app.get("/state")
def get_state():
    global env

    if env is None:
        return {"error": "Call /reset first"}

    return {
        "observation": env.state().model_dump()
    }

# ── Optional cleanup ────────────────────────────────────────────────────────
@app.post("/close")
def close():
    """
    Closes environment (optional, good practice)
    """
    global env

    if env is not None:
        env.close()
        env = None

    return {"status": "closed"}