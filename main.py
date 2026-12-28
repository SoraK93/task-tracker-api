from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, model_validator
from itertools import count
from typing import ClassVar

app = FastAPI()


class TaskModel(BaseModel):
    title: str = Field(description="Details of the current task", min_length=1, max_length=500)
    done: bool = Field(description="Status of current task", default=False)


class Task(TaskModel):
    _counter: ClassVar[count] = count(1)
    id: int = Field(default=0)
    
    @model_validator(mode="after")
    def assign_id(self):
        if self.id == 0:
            self.id = next(self._counter)
        return self
        

task_db: dict[int, Task] = {}


@app.get("/tasks", response_model=dict[int, Task], status_code=200)
async def get_tasks():
    return task_db


@app.get("/tasks/{id}", response_model=Task, status_code=200)
async def get_task_by_id(id: int):
    task = task_db.get(id, None)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Error: Not Found.\nTask ID=[{id}] incorrect.")
    return task


@app.post("/tasks", response_model=Task, status_code=201)
async def add_tasks(task: TaskModel):
    new_task = Task(**task.model_dump())
    task_db[new_task.id] = new_task
    return new_task


@app.put("/tasks/{id}", response_model=Task, status_code=200)
async def update_task_by_id(id: int, task: TaskModel):
    if id not in task_db:
        raise HTTPException(status_code=404, detail=f"Error: Not Found.\nTask ID=[{id}] incorrect.")
    task_db[id] = Task(id=task_db[id].id, **task.model_dump())
    return task_db[id]


@app.delete("/tasks/{id}", status_code=204)
async def delete_task_by_id(id: int):
    if id not in task_db:
        raise HTTPException(status_code=404, detail=f"Error: Not Found.\nTask ID=[{id}] incorrect.")
    del task_db[id]

@app.get("/health", status_code=200)
async def check_health():
    return {"status": "ok"}