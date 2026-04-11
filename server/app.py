from fastapi import FastAPI
from pydantic import BaseModel
from environment import SocialMediaDetoxEnv
import uvicorn

app = FastAPI()

env = None


class ActionInput(BaseModel):
    action: int


@app.get("/")
def home():
    return {"status": "ok"}


@app.post("/reset")
def reset(task: str = "easy"):
    global env
    env = SocialMediaDetoxEnv(task)
    state = env.reset()
    return {"observation": state.model_dump()}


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


@app.get("/state")
def get_state():
    global env

    if env is None:
        return {"error": "Call /reset first"}

    return {"observation": env.state().model_dump()}


def main():
    uvicorn.run("server.app:app", host="0.0.0.0", port=7860)


if __name__ == "__main__":
    main()