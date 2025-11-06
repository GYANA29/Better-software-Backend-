from typing import List

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Comment, Task
from ..schemas import CommentCreate, CommentRead, CommentUpdate


router = APIRouter()


def _require_task(task_id: int, db: Session) -> Task:
	task = db.get(Task, task_id)
	if not task:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
	return task


@router.get("/tasks/{task_id}/comments", response_model=List[CommentRead])
def list_comments_for_task(
	task_id: int = Path(..., ge=1),
	db: Session = Depends(get_db),
):
	_ = _require_task(task_id, db)
	comments = (
		db.query(Comment)
		.filter(Comment.task_id == task_id)
		.order_by(Comment.created_at.asc())
		.all()
	)
	return comments


@router.post(
	"/tasks/{task_id}/comments",
	response_model=CommentRead,
	status_code=status.HTTP_201_CREATED,
)
def create_comment_for_task(
	task_id: int = Path(..., ge=1),
	payload: CommentCreate = ...,
	db: Session = Depends(get_db),
):
	_ = _require_task(task_id, db)
	comment = Comment(task_id=task_id, content=payload.content, author=payload.author)
	db.add(comment)
	db.commit()
	db.refresh(comment)
	return comment


@router.get("/comments/{comment_id}", response_model=CommentRead)
def get_comment(comment_id: int, db: Session = Depends(get_db)):
	comment = db.get(Comment, comment_id)
	if not comment:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
	return comment


@router.patch("/comments/{comment_id}", response_model=CommentRead)
def update_comment(
	comment_id: int,
	payload: CommentUpdate,
	db: Session = Depends(get_db),
):
	comment = db.get(Comment, comment_id)
	if not comment:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")

	if payload.content is not None:
		comment.content = payload.content
	if payload.author is not None:
		comment.author = payload.author

	db.add(comment)
	db.commit()
	db.refresh(comment)
	return comment


@router.delete("/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(comment_id: int, db: Session = Depends(get_db)):
	comment = db.get(Comment, comment_id)
	if not comment:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
	db.delete(comment)
	db.commit()
	return None


