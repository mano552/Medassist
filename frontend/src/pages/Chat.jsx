import { useEffect, useMemo, useRef, useState } from 'react';
import Navbar from '../components/Navbar';
import { Send, MessageSquare, Users } from 'lucide-react';

const WS_BASE = 'ws://127.0.0.1:8000/ws/chat';

export default function Chat() {
  const token = localStorage.getItem('token');
  const role = localStorage.getItem('role');
  const myId = Number(localStorage.getItem('user_id') || 0);

  const [mode, setMode] = useState('direct'); // direct | room
  const [receiverId, setReceiverId] = useState('');
  const [roomId, setRoomId] = useState(role === 'admin' ? 'admin' : 'doctor_pharma');
  const [connected, setConnected] = useState(false);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const wsRef = useRef(null);
  const endRef = useRef(null);

  const wsUrl = useMemo(() => {
    const params = new URLSearchParams();
    params.set('token', token || '');
    if (mode === 'direct' && receiverId) params.set('receiver_id', receiverId);
    if (mode === 'room' && roomId) params.set('room_id', roomId);
    return `${WS_BASE}?${params.toString()}`;
  }, [token, mode, receiverId, roomId]);

  useEffect(() => {
    if (!token) return;

    // close existing
    if (wsRef.current) {
      try { wsRef.current.close(); } catch {}
      wsRef.current = null;
    }

    // only connect when we have enough info
    if (mode === 'direct' && !receiverId) {
      setConnected(false);
      return;
    }
    if (mode === 'room' && !roomId) {
      setConnected(false);
      return;
    }

    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);
    ws.onerror = () => setConnected(false);
    ws.onmessage = (evt) => {
      try {
        const payload = JSON.parse(evt.data);
        if (payload.type === 'message') {
          setMessages((prev) => [...prev, payload]);
        }
      } catch {}
    };

    return () => {
      try { ws.close(); } catch {}
    };
  }, [wsUrl, token, mode, receiverId, roomId]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages.length]);

  const send = () => {
    const text = input.trim();
    if (!text || !wsRef.current || wsRef.current.readyState !== 1) return;
    const payload =
      mode === 'direct'
        ? { message: text, receiver_id: Number(receiverId) }
        : { message: text, room_id: roomId };
    wsRef.current.send(JSON.stringify(payload));
    setInput('');
  };

  const canUseAdminRoom = role === 'admin';
  const canUseDoctorPharma = ['doctor', 'pharmacist', 'admin'].includes(role);

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar title="Chat" />

      <div className="max-w-6xl mx-auto p-6 grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left: controls */}
        <div className="bg-white rounded-2xl shadow p-5">
          <h2 className="font-bold text-primary flex items-center gap-2 mb-4">
            <MessageSquare size={18} className="text-turquoise" /> Start a chat
          </h2>

          <div className="flex gap-2 mb-4">
            <button
              onClick={() => setMode('direct')}
              className={`flex-1 px-3 py-2 rounded-xl text-sm font-medium ${
                mode === 'direct' ? 'bg-primary text-white' : 'bg-gray-100 text-gray-700'
              }`}
            >
              Direct
            </button>
            <button
              onClick={() => setMode('room')}
              className={`flex-1 px-3 py-2 rounded-xl text-sm font-medium ${
                mode === 'room' ? 'bg-primary text-white' : 'bg-gray-100 text-gray-700'
              }`}
            >
              Rooms
            </button>
          </div>

          {mode === 'direct' ? (
            <div className="space-y-2">
              <label className="text-xs text-gray-500">Receiver User ID</label>
              <input
                value={receiverId}
                onChange={(e) => setReceiverId(e.target.value.replace(/[^\d]/g, ''))}
                className="w-full border-2 border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-turquoise"
                placeholder="e.g. 12"
              />
              <p className="text-xs text-gray-400">
                Your user_id: <span className="font-mono">{myId || '—'}</span>
              </p>
            </div>
          ) : (
            <div className="space-y-2">
              <label className="text-xs text-gray-500">Room</label>
              <select
                value={roomId}
                onChange={(e) => setRoomId(e.target.value)}
                className="w-full border-2 border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-turquoise"
              >
                {canUseDoctorPharma && <option value="doctor_pharma">Doctor ↔ Pharmacist</option>}
                {canUseAdminRoom && <option value="admin">Admin Room</option>}
              </select>
              {!canUseDoctorPharma && (
                <p className="text-xs text-gray-400">Rooms are for staff (doctor/pharmacist/admin).</p>
              )}
            </div>
          )}

          <div className="mt-4 flex items-center gap-2 text-xs">
            <span
              className={`inline-block w-2 h-2 rounded-full ${connected ? 'bg-green-500' : 'bg-gray-300'}`}
            />
            <span className="text-gray-600">{connected ? 'Connected' : 'Not connected'}</span>
          </div>
        </div>

        {/* Right: chat */}
        <div className="lg:col-span-2 bg-white rounded-2xl shadow flex flex-col overflow-hidden">
          <div className="px-5 py-4 border-b flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Users size={18} className="text-turquoise" />
              <div>
                <p className="font-semibold text-gray-800 text-sm">
                  {mode === 'direct' ? `Direct chat` : `Room: ${roomId}`}
                </p>
                <p className="text-xs text-gray-400">Messages are stored in database.</p>
              </div>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-5 space-y-3 bg-gray-50">
            {messages.length === 0 ? (
              <div className="h-full flex items-center justify-center text-gray-400 text-sm">
                No messages yet.
              </div>
            ) : (
              messages.map((m) => {
                const mine = m.sender_id === myId;
                return (
                  <div key={m.id} className={`flex ${mine ? 'justify-end' : 'justify-start'}`}>
                    <div
                      className={`max-w-[75%] rounded-2xl px-4 py-3 shadow-sm ${
                        mine ? 'bg-primary text-white' : 'bg-white border'
                      }`}
                    >
                      <p className={`text-xs mb-1 ${mine ? 'text-white/70' : 'text-gray-400'}`}>
                        {mine ? 'You' : m.sender_name || `User ${m.sender_id}`}
                      </p>
                      <p className="text-sm whitespace-pre-wrap">{m.message}</p>
                    </div>
                  </div>
                );
              })
            )}
            <div ref={endRef} />
          </div>

          <div className="p-4 border-t bg-white">
            <div className="flex gap-2">
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && send()}
                className="flex-1 border-2 border-gray-200 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-turquoise"
                placeholder="Type a message..."
              />
              <button
                onClick={send}
                className="bg-turquoise hover:bg-teal text-white px-5 rounded-xl transition flex items-center gap-2"
              >
                <Send size={16} /> Send
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

