from datetime import datetime, timezone
from typing import Optional

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, status

from app.deps import get_current_user
from app.mongo import get_task_collection
from app.schemas import TaskCreate, TaskUpdate, TaskOut, StatusType

router = APIRouter(prefix="/tasks", tags=["tasks"])


def _serialize(doc: dict) -> dict:
    doc = dict(doc)
    doc["id"] = str(doc.pop("_id"))
    return doc


def _get_owned_task_or_404(collection, task_id: str, user_id: int) -> dict:
    try:
        oid = ObjectId(task_id)
    except InvalidId:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")

    task = collection.find_one({"_id": oid, "user_id": user_id})
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.get("", response_model=list[TaskOut])
def list_tasks(
    status: Optional[StatusType] = None,
    current_user: dict = Depends(get_current_user),
):
    collection = get_task_collection()
    query = {"user_id": current_user["user_id"]}
    if status:
        query["status"] = status

    tasks = collection.find(query).sort("created_at", -1)
    return [_serialize(t) for t in tasks]


@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, current_user: dict = Depends(get_current_user)):
    collection = get_task_collection()
    now = datetime.now(timezone.utc)

    doc = payload.model_dump()
    doc["due_date"] = doc["due_date"].isoformat() if doc.get("due_date") else None
    doc["user_id"] = current_user["user_id"]
    doc["created_at"] = now
    doc["updated_at"] = now

    result = collection.insert_one(doc)
    created = collection.find_one({"_id": result.inserted_id})
    return _serialize(created)


@router.put("/{task_id}", response_model=TaskOut)
def update_task(
    task_id: str, payload: TaskUpdate, current_user: dict = Depends(get_current_user)
):
    collection = get_task_collection()
    _get_owned_task_or_404(collection, task_id, current_user["user_id"])

    updates = payload.model_dump(exclude_unset=True)
    if "due_date" in updates and updates["due_date"] is not None:
        updates["due_date"] = updates["due_date"].isoformat()
    updates["updated_at"] = datetime.now(timezone.utc)

    collection.update_one({"_id": ObjectId(task_id)}, {"$set": updates})
    updated = collection.find_one({"_id": ObjectId(task_id)})
    return _serialize(updated)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: str, current_user: dict = Depends(get_current_user)):
    collection = get_task_collection()
    _get_owned_task_or_404(collection, task_id, current_user["user_id"])
    collection.delete_one({"_id": ObjectId(task_id)})
    return None