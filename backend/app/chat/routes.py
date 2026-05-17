from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_

from ..database import get_db
from ..models.user import User, Role
from ..models.chat import ChatMessage
from ..security.auth import decode_token, get_current_user
from ..security.audit import log_action

from .connection_manager import ConnectionManager


rest_router = APIRouter(prefix="/api/chat", tags=["Chat"])
ws_router = APIRouter()
manager = ConnectionManager()


def _pair_room(a: int, b: int) -> str:
    x, y = sorted([a, b])
    return f"u{x}_u{y}"


@rest_router.get("/conversations")
def conversations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    msgs = (
        db.query(ChatMessage)
        .filter(or_(ChatMessage.sender_id == current_user.id, ChatMessage.receiver_id == current_user.id))
        .order_by(ChatMessage.created_at.desc())
        .limit(200)
        .all()
    )
    seen = {}
    for m in msgs:
        other = m.receiver_id if m.sender_id == current_user.id else m.sender_id
        if m.room_id:
            key = f"room:{m.room_id}"
        else:
            key = f"user:{other}"
        if key not in seen:
            seen[key] = {
                "key": key,
                "room_id": m.room_id,
                "other_user_id": other,
                "last_message": m.message,
                "last_at": str(m.created_at),
            }
    return {"conversations": list(seen.values())}


@rest_router.get("/history")
def history(
    other_user_id: int = Query(..., gt=0),
    limit: int = Query(50, gt=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    room = _pair_room(current_user.id, other_user_id)
    msgs = (
        db.query(ChatMessage)
        .filter(ChatMessage.room_id == room)
        .order_by(ChatMessage.created_at.desc())
        .limit(limit)
        .all()
    )
    return {
        "room_id": room,
        "messages": [
            {
                "id": m.id,
                "sender_id": m.sender_id,
                "receiver_id": m.receiver_id,
                "room_id": m.room_id,
                "message": m.message,
                "created_at": str(m.created_at),
            }
            for m in reversed(msgs)
        ],
    }


@ws_router.websocket("/ws/chat")
async def ws_chat(websocket: WebSocket, token: str = Query(...), room_id: str | None = Query(None), receiver_id: int | None = Query(None)):
    """
    WebSocket chat.

    - Direct chat: pass receiver_id (room auto: u<min>_<max>)
    - Rooms:
      - room_id="admin"           => admins communication
      - room_id="doctor_pharma"   => doctor <-> pharmacist channel
    Auth: token is JWT access token (same as REST).
    """
    # auth
    try:
        payload = decode_token(token)
        user_email = payload.get("sub")
        user_id = payload.get("user_id")
        if not user_email or not user_id:
            await websocket.close(code=4001)
            return
    except Exception:
        await websocket.close(code=4001)
        return

    # DB session manual (websocket can't use Depends reliably here)
    from ..database import SessionLocal
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == int(user_id)).first()
        if not user or not user.is_active:
            await websocket.close(code=4001)
            return
        if user.role in [Role.DOCTOR, Role.PHARMACIST] and not getattr(user, "is_approved", False):
            await websocket.close(code=4003)
            return

        await manager.connect(user.id, websocket)

        # determine room
        effective_room = None
        if receiver_id:
            effective_room = _pair_room(user.id, int(receiver_id))
        elif room_id:
            effective_room = room_id

        if effective_room:
            # guard room membership rules
            if effective_room == "admin" and user.role != Role.ADMIN:
                await websocket.close(code=4003)
                return
            if effective_room == "doctor_pharma" and user.role not in [Role.DOCTOR, Role.PHARMACIST, Role.ADMIN]:
                await websocket.close(code=4003)
                return

            manager.join_room(effective_room, user.id)

        while True:
            data = await websocket.receive_json()
            msg = str(data.get("message", "")).strip()
            to_user = data.get("receiver_id")
            to_room = data.get("room_id")
            if not msg:
                continue

            # resolve target
            target_room = None
            target_receiver = None
            if to_user:
                target_receiver = int(to_user)
                target_room = _pair_room(user.id, target_receiver)
            elif to_room:
                target_room = str(to_room)
            elif effective_room:
                target_room = effective_room

            # enforce room rules
            if target_room == "admin" and user.role != Role.ADMIN:
                await manager.send_to_user(user.id, {"type": "error", "detail": "Admin room not allowed"})
                continue
            if target_room == "doctor_pharma" and user.role not in [Role.DOCTOR, Role.PHARMACIST, Role.ADMIN]:
                await manager.send_to_user(user.id, {"type": "error", "detail": "Room not allowed"})
                continue

            # persist message
            chat = ChatMessage(
                sender_id=user.id,
                receiver_id=target_receiver,
                room_id=target_room,
                message=msg,
            )
            db.add(chat)
            db.commit()
            db.refresh(chat)

            payload = {
                "type": "message",
                "id": chat.id,
                "sender_id": user.id,
                "sender_name": user.full_name,
                "receiver_id": target_receiver,
                "room_id": target_room,
                "message": msg,
                "created_at": str(chat.created_at),
            }

            # deliver
            if target_receiver:
                await manager.send_to_user(target_receiver, payload)
                await manager.send_to_user(user.id, payload)
            elif target_room:
                manager.join_room(target_room, user.id)
                await manager.broadcast_room(target_room, payload)
            else:
                await manager.send_to_user(user.id, payload)

    except WebSocketDisconnect:
        manager.disconnect(int(user_id))
    finally:
        db.close()


__all__ = ["rest_router", "ws_router"]

