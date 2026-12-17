import html

from fastapi import FastAPI, HTTPException, Form
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from pydantic import BaseModel

from todo_app import store


app = FastAPI(title="Todo")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _todo_row(todo: dict) -> str:
    """Render a single todo row as an HTML fragment."""
    title = html.escape(todo["title"])
    style = "style='text-decoration: line-through;'" if todo["done"] else ""
    toggle_label = "Undo" if todo["done"] else "Done"
    return (
        f'<div class="todo-row">'
        f'  <span {style}>{title}</span>'
        f'  <form action="/todos/{todo["id"]}/toggle" method="post">'
        f'    <button type="submit">{toggle_label}</button>'
        f'  </form>'
        f'  <form action="/todos/{todo["id"]}/delete" method="post">'
        f'    <button type="submit">Delete</button>'
        f'  </form>'
        f'</div>'
    )


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------

@app.get("/health")
async def health():
    return {"status": "ok"}


# ---------------------------------------------------------------------------
# JSON API  (unchanged)
# ---------------------------------------------------------------------------

class TodoCreate(BaseModel):
    title: str


class TodoUpdate(BaseModel):
    done: bool


@app.get("/api/version")
async def get_version():
    return {"version": "1.0.0"}


@app.get("/api/todos")
async def get_todos():
    return store.list_todos()


@app.get("/api/todos/open")
async def get_open_todos():
    return store.list_open_todos()


@app.get("/api/todos/stats")
async def get_stats():
    stats = store.get_stats()
    return {
        "total": stats["total"],
        "completed": stats["done"],
        "open": stats["open"],
    }


@app.get("/api/todos/count")
async def get_count():
    return {"count": store.get_count()}


@app.get("/api/todos/search")
async def search_todos(q: str):
    return store.search_todos(q)


@app.post("/api/todos", status_code=201)
async def create_todo(body: TodoCreate):
    title = body.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="Title must not be empty")
    return store.create_todo(title)


@app.get("/api/todos/completed/count")
async def get_completed_count():
    return {"count": store.get_completed_count()}


@app.get("/api/todos/completed/ids")
async def get_completed_ids():
    return {"ids": store.get_completed_ids()}


@app.patch("/api/todos/{todo_id}")
async def update_todo(todo_id: int, body: TodoUpdate):
    try:
        return store.update_todo(todo_id, body.done)
    except ValueError:
        raise HTTPException(status_code=404, detail="Todo not found")


@app.patch("/api/todos/{todo_id}/toggle")
async def toggle_todo_api(todo_id: int):
    try:
        return store.toggle_todo(todo_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Todo not found")


@app.post("/api/todos/{todo_id}/duplicate", status_code=201)
async def duplicate_todo_api(todo_id: int):
    try:
        return store.duplicate_todo(todo_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Todo not found")


@app.delete("/api/todos/completed", status_code=200)
async def delete_completed_todos():
    return {"deleted": store.delete_completed_todos()}


@app.delete("/api/todos/{todo_id}", status_code=204)
async def delete_todo(todo_id: int):
    try:
        store.delete_todo(todo_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Todo not found")


# ---------------------------------------------------------------------------
# Web page
# ---------------------------------------------------------------------------

@app.get("/")
async def index():
    todos = store.list_todos()
    rows = "\n".join(_todo_row(t) for t in todos)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Todo</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 32rem; margin: 2rem auto; padding: 0 1rem; }}
  .todo-row {{ display: flex; align-items: center; gap: .5rem; margin: .5rem 0; }}
</style>
</head>
<body>
<h1>Todo</h1>
<form action="/todos" method="post">
  <input type="text" name="title" placeholder="What needs to be done?">
  <button type="submit">Add</button>
</form>
{rows}
</body>
</html>"""
    return HTMLResponse(page)


@app.get("/todos/stats")
async def get_stats_web():
    stats = store.get_stats()
    return {"total": stats["total"], "completed": stats["done"]}


@app.get("/todos/oldest")
async def get_oldest_todo():
    try:
        return store.get_oldest_open_todo()
    except ValueError:
        raise HTTPException(status_code=404, detail="No open todos")


@app.post("/todos")
async def create_todo_form(title: str = Form(default="")):
    title = title.strip()
    if not title:
        return RedirectResponse("/", status_code=303)
    store.create_todo(title)
    return RedirectResponse("/", status_code=303)


@app.post("/todos/{todo_id}/toggle")
async def toggle_todo(todo_id: int):
    todos = store.list_todos()
    todo = next((t for t in todos if t["id"] == todo_id), None)
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    store.update_todo(todo_id, not todo["done"])
    return RedirectResponse("/", status_code=303)


@app.post("/todos/{todo_id}/delete")
async def delete_todo_form(todo_id: int):
    try:
        store.delete_todo(todo_id)
    except ValueError:
        raise HTTPException(status_code=404, detail="Todo not found")
    return RedirectResponse("/", status_code=303)
