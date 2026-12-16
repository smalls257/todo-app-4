from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel

from todo_app import store


app = FastAPI(title="Todo")


@app.get("/health")
async def health():
    return {"status": "ok"}


class TodoCreate(BaseModel):
    title: str


class TodoUpdate(BaseModel):
    done: bool


@app.get("/api/todos")
async def get_todos():
    return store.list_todos()


@app.post("/api/todos", status_code=201)
async def create_todo(body: TodoCreate):
    title = body.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="Title must not be empty")
    return store.create_todo(title)


@app.patch("/api/todos/{todo_id}")
async def update_todo(todo_id: int, body: TodoUpdate):
    try:
        return store.update_todo(todo_id, body.done)
    except ValueError:
        raise HTTPException(status_code=404, detail="Todo not found")


@app.delete("/api/todos/{todo_id}", status_code=204)
async def delete_todo(todo_id: int):
    try:
        store.delete_todo(todo_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Todo not found")
