from __future__ import annotations

import logging
from typing import Dict, Set, Optional

from fastapi import WebSocket

logger = logging.getLogger("medassist.chat")


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: Dict[int, WebSocket] = {}
        self._rooms: Dict[str, Set[int]] = {}

    async def connect(self, user_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections[user_id] = websocket
        logger.info("ws_connect user_id=%s", user_id)

    def disconnect(self, user_id: int) -> None:
        self._connections.pop(user_id, None)
        for room in list(self._rooms.keys()):
            self._rooms[room].discard(user_id)
            if not self._rooms[room]:
                self._rooms.pop(room, None)
        logger.info("ws_disconnect user_id=%s", user_id)

    def join_room(self, room_id: str, user_id: int) -> None:
        self._rooms.setdefault(room_id, set()).add(user_id)

    async def send_to_user(self, user_id: int, payload: dict) -> None:
        ws = self._connections.get(user_id)
        if not ws:
            return
        try:
            await ws.send_json(payload)
        except Exception:
            self.disconnect(user_id)

    async def broadcast_room(self, room_id: str, payload: dict, exclude_user: Optional[int] = None) -> None:
        users = list(self._rooms.get(room_id, set()))
        for uid in users:
            if exclude_user is not None and uid == exclude_user:
                continue
            await self.send_to_user(uid, payload)

