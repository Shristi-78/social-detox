from fastapi import FastAPI
from environment import SocialMediaDetoxEnv

app = FastAPI()

@app.get("/")
def home():
    return {"status": "ok"}

@app.get("/reset")
def reset():
    env = SocialMediaDetoxEnv("easy")
    state = env.reset()
    return state.model_dump()