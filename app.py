from fastapi import FastAPI
import subprocess

app = FastAPI()

@app.get("/")
def run():
    result = subprocess.run(
        ["python", "inference.py"],
        capture_output=True,
        text=True
    )
    return {
        "status": "success",
        "output": result.stdout
    }