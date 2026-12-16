from fastapi import FastAPI

app = FastAPI(title="Todo")


@app.get("/health")
async def health():
    return {"status": "ok"}
