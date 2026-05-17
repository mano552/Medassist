"""
Messaging system — doctors, patients, pharmacists, admin can message each other.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from ..database import get_db
from ..security.auth import get_current_user
from ..models.user import User
from ..models.message import Message

router = APIRouter(tags=["Messages"])


class MessageCreate(BaseModel):
    receiver_id: int
    subject: Optional[str] = None
    body: str


@router.post("/send")
def send_message(
    data: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    receiver = db.query(User).filter(User.id == data.receiver_id).first()
    if not receiver:
        raise HTTPException(status_code=404, detail="Recipient not found")
    if receiver.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot send message to yourself")

    msg = Message(
        sender_id=current_user.id,
        receiver_id=data.receiver_id,
        subject=data.subject or "No Subject",
        body=data.body
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return {"message": "Message sent successfully", "id": msg.id}


@router.get("/inbox")
def get_inbox(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    msgs = db.query(Message).filter(
        Message.receiver_id == current_user.id
    ).order_by(Message.created_at.desc()).all()

    return [_fmt(m, current_user.id) for m in msgs]


@router.get("/sent")
def get_sent(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    msgs = db.query(Message).filter(
        Message.sender_id == current_user.id
    ).order_by(Message.created_at.desc()).all()

    return [_fmt(m, current_user.id) for m in msgs]


@router.get("/unread-count")
def unread_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    count = db.query(Message).filter(
        Message.receiver_id == current_user.id,
        Message.is_read == False
    ).count()
    return {"unread": count}


@router.put("/{msg_id}/read")
def mark_read(
    msg_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    msg = db.query(Message).filter(
        Message.id == msg_id,
        Message.receiver_id == current_user.id
    ).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")
    msg.is_read = True
    db.commit()
    return {"message": "Marked as read"}


@router.delete("/{msg_id}")
def delete_message(
    msg_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    msg = db.query(Message).filter(
        Message.id == msg_id
    ).filter(
        (Message.sender_id == current_user.id) | (Message.receiver_id == current_user.id)
    ).first()
    if not msg:
        raise HTTPException(status_code=404, detail="Message not found")
    db.delete(msg)
    db.commit()
    return {"message": "Deleted"}


def _fmt(m: Message, current_user_id: int) -> dict:
    return {
        "id": m.id,
        "sender_id": m.sender_id,
        "sender_name": m.sender.full_name if m.sender else "Unknown",
        "sender_role": m.sender.role.value if m.sender else "",
        "receiver_id": m.receiver_id,
        "receiver_name": m.receiver.full_name if m.receiver else "Unknown",
        "subject": m.subject,
        "body": m.body,
        "is_read": m.is_read,
        "created_at": str(m.created_at)
    }
