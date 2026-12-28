from fastapi import FastAPI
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
        

taskList: list[Task] = []


@app.get("/tasks", response_model=list[Task], status_code=200)
async def get_tasks():
    return taskList


@app.post("/tasks", response_model=Task, status_code=201)
async def add_tasks(task: TaskModel):
    new_task = Task(**task.model_dump())
    taskList.append(new_task)
    return new_task


@app.get("/health", status_code=200)
async def check_health():
    return {"status": "ok"}