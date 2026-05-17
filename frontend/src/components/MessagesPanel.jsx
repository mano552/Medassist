import { useState, useEffect } from 'react';
import API from '../api/axios';
import { Send, Inbox, Trash2, X, ChevronLeft, MessageSquare } from 'lucide-react';

export default function MessagesPanel({ onClose }) {
  const [tab, setTab] = useState('inbox');
  const [inbox, setInbox] = useState([]);
  const [sent, setSent] = useState([]);
  const [users, setUsers] = useState([]);
  const [selected, setSelected] = useState(null);
  const [composing, setComposing] = useState(false);
  const [form, setForm] = useState({ receiver_id: '', subject: '', body: '' });
  const [sending, setSending] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const myId = parseInt(localStorage.getItem('user_id'));

  useEffect(() => {
    fetchInbox();
    fetchSent();
    fetchUsers();
  }, []);

  const fetchInbox = async () => {
    try { const r = await API.get('/messages/inbox'); setInbox(r.data); } catch {}
  };
  const fetchSent = async () => {
    try { const r = await API.get('/messages/sent'); setSent(r.data); } catch {}
  };
  const fetchUsers = async () => {
    try { const r = await API.get('/auth/users'); setUsers(r.data); } catch {}
  };

  const openMessage = async (msg) => {
    setSelected(msg);
    setComposing(false);
    if (!msg.is_read && msg.receiver_id === myId) {
      try {
        await API.put(`/messages/${msg.id}/read`);
        setInbox(prev => prev.map(m => m.id === msg.id ? { ...m, is_read: true } : m));
      } catch {}
    }
  };

  const deleteMsg = async (id, e) => {
    e.stopPropagation();
    try {
      await API.delete(`/messages/${id}`);
      setInbox(prev => prev.filter(m => m.id !== id));
      setSent(prev => prev.filter(m => m.id !== id));
      if (selected?.id === id) setSelected(null);
    } catch {}
  };

  const sendMessage = async (e) => {
    e.preventDefault();
    if (!form.receiver_id || !form.body.trim()) { setError('Recipient and message are required'); return; }
    setSending(true); setError(''); setSuccess('');
    try {
      await API.post('/messages/send', {
        receiver_id: parseInt(form.receiver_id),
        subject: form.subject || 'No Subject',
        body: form.body
      });
      setSuccess('Message sent successfully!');
      setForm({ receiver_id: '', subject: '', body: '' });
      fetchSent();
      setTimeout(() => { setComposing(false); setSuccess(''); setTab('sent'); }, 1500);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to send message');
    }
    setSending(false);
  };

  const replyTo = (msg) => {
    setForm({
      receiver_id: String(msg.sender_id === myId ? msg.receiver_id : msg.sender_id),
      subject: msg.subject?.startsWith('Re:') ? msg.subject : `Re: ${msg.subject}`,
      body: ''
    });
    setComposing(true);
    setSelected(null);
  };

  const currentList = tab === 'inbox' ? inbox : sent;
  const unread = inbox.filter(m => !m.is_read).length;

  const roleColor = {
    admin: 'bg-purple-100 text-purple-700',
    doctor: 'bg-blue-100 text-blue-700',
    patient: 'bg-green-100 text-green-700',
    pharmacist: 'bg-orange-100 text-orange-700'
  };

  const avatar = (name = '') => name.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase();
  const avatarBg = ['bg-blue-500', 'bg-green-500', 'bg-purple-500', 'bg-orange-500', 'bg-teal-500'];
  const getAvatarBg = (id) => avatarBg[id % avatarBg.length];

  return (
    <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-4xl max-h-[90vh] flex flex-col overflow-hidden">

        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b bg-primary text-white rounded-t-2xl">
          <div className="flex items-center gap-3">
            <MessageSquare size={22} />
            <h2 className="text-lg font-bold">Messages</h2>
            {unread > 0 && (
              <span className="bg-red-500 text-white text-xs px-2 py-0.5 rounded-full font-bold">{unread}</span>
            )}
          </div>
          <div className="flex items-center gap-3">
            <button onClick={() => { setComposing(true); setSelected(null); }}
              className="flex items-center gap-2 bg-white/20 hover:bg-white/30 px-4 py-2 rounded-xl text-sm font-medium transition">
              <Send size={15} /> Compose
            </button>
            <button onClick={onClose} className="p-2 hover:bg-white/20 rounded-xl transition">
              <X size={20} />
            </button>
          </div>
        </div>

        <div className="flex flex-1 overflow-hidden">
          {/* Sidebar */}
          <div className="w-72 border-r flex flex-col">
            {/* Tabs */}
            <div className="flex border-b">
              {[
                { key: 'inbox', label: 'Inbox', icon: <Inbox size={15} />, count: unread },
                { key: 'sent', label: 'Sent', icon: <Send size={15} /> }
              ].map(t => (
                <button key={t.key} onClick={() => { setTab(t.key); setSelected(null); setComposing(false); }}
                  className={`flex-1 flex items-center justify-center gap-1.5 py-3 text-sm font-medium border-b-2 transition ${
                    tab === t.key ? 'border-turquoise text-turquoise' : 'border-transparent text-gray-500 hover:text-gray-700'
                  }`}>
                  {t.icon} {t.label}
                  {t.count > 0 && <span className="bg-red-500 text-white text-xs px-1.5 rounded-full">{t.count}</span>}
                </button>
              ))}
            </div>

            {/* Message list */}
            <div className="flex-1 overflow-y-auto">
              {currentList.length === 0 ? (
                <div className="flex flex-col items-center justify-center h-full text-gray-300 p-6">
                  <MessageSquare size={40} />
                  <p className="mt-2 text-sm text-gray-400">{tab === 'inbox' ? 'No messages' : 'Nothing sent yet'}</p>
                </div>
              ) : currentList.map(msg => {
                const other = tab === 'inbox' ? msg.sender_name : msg.receiver_name;
                const otherId = tab === 'inbox' ? msg.sender_id : msg.receiver_id;
                return (
                  <div key={msg.id} onClick={() => openMessage(msg)}
                    className={`flex items-start gap-3 px-4 py-3 cursor-pointer border-b hover:bg-gray-50 transition ${
                      selected?.id === msg.id ? 'bg-cyan/10 border-l-2 border-l-turquoise' : ''
                    } ${!msg.is_read && tab === 'inbox' ? 'bg-blue-50/50' : ''}`}>
                    <div className={`w-9 h-9 rounded-full ${getAvatarBg(otherId)} text-white text-xs font-bold flex items-center justify-center shrink-0`}>
                      {avatar(other)}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between">
                        <p className={`text-sm truncate ${!msg.is_read && tab === 'inbox' ? 'font-bold text-gray-900' : 'font-medium text-gray-700'}`}>
                          {other}
                        </p>
                        <button onClick={(e) => deleteMsg(msg.id, e)}
                          className="text-gray-300 hover:text-red-500 transition shrink-0 ml-1">
                          <Trash2 size={13} />
                        </button>
                      </div>
                      <p className={`text-xs truncate ${!msg.is_read && tab === 'inbox' ? 'text-gray-700 font-medium' : 'text-gray-500'}`}>
                        {msg.subject}
                      </p>
                      <p className="text-xs text-gray-400 truncate">{msg.body?.slice(0, 40)}...</p>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Main area */}
          <div className="flex-1 flex flex-col min-h-0 overflow-hidden">
            {composing ? (
              /* Compose */
              <form onSubmit={sendMessage} className="flex flex-col h-full min-h-0 p-6 gap-4 overflow-y-auto">
                <div className="flex items-center gap-3 mb-2">
                  <button type="button" onClick={() => setComposing(false)} className="text-gray-400 hover:text-gray-600">
                    <ChevronLeft size={20} />
                  </button>
                  <h3 className="font-bold text-gray-800 text-lg">New Message</h3>
                </div>

                {error && <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-2 rounded-xl text-sm">{error}</div>}
                {success && <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-2 rounded-xl text-sm">✅ {success}</div>}

                <div>
                  <label className="text-xs font-medium text-gray-500 mb-1 block uppercase tracking-wide">To *</label>
                  <select value={form.receiver_id} onChange={e => setForm(f => ({ ...f, receiver_id: e.target.value }))}
                    className="w-full border-2 border-gray-200 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-turquoise">
                    <option value="">Select recipient...</option>
                    {users.filter(u => u.id !== myId).map(u => (
                      <option key={u.id} value={u.id}>
                        {u.full_name} ({u.role})
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="text-xs font-medium text-gray-500 mb-1 block uppercase tracking-wide">Subject</label>
                  <input type="text" placeholder="Message subject..."
                    value={form.subject} onChange={e => setForm(f => ({ ...f, subject: e.target.value }))}
                    className="w-full border-2 border-gray-200 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-turquoise" />
                </div>

                <div className="flex-1 flex flex-col">
                  <label className="text-xs font-medium text-gray-500 mb-1 block uppercase tracking-wide">Message *</label>
                  <textarea
                    placeholder="Write your message here..."
                    value={form.body} onChange={e => setForm(f => ({ ...f, body: e.target.value }))}
                    className="flex-1 border-2 border-gray-200 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-turquoise resize-none min-h-[160px]" />
                </div>

                <div className="flex gap-3">
                  <button type="button" onClick={() => setComposing(false)}
                    className="flex-1 border-2 border-gray-200 text-gray-600 py-3 rounded-xl font-medium hover:bg-gray-50 transition">
                    Cancel
                  </button>
                  <button type="submit" disabled={sending}
                    className="flex-1 bg-primary text-white py-3 rounded-xl font-semibold hover:bg-teal transition disabled:opacity-60 flex items-center justify-center gap-2">
                    <Send size={16} /> {sending ? 'Sending...' : 'Send Message'}
                  </button>
                </div>
              </form>

            ) : selected ? (
              /* Read message */
              <div className="flex flex-col h-full p-6">
                <div className="flex items-center gap-3 mb-5">
                  <button onClick={() => setSelected(null)} className="text-gray-400 hover:text-gray-600">
                    <ChevronLeft size={20} />
                  </button>
                  <div className="flex-1">
                    <h3 className="font-bold text-gray-800 text-lg">{selected.subject}</h3>
                  </div>
                </div>

                <div className="flex items-center gap-3 mb-5 pb-4 border-b">
                  <div className={`w-10 h-10 rounded-full ${getAvatarBg(selected.sender_id)} text-white text-sm font-bold flex items-center justify-center`}>
                    {avatar(selected.sender_name)}
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <p className="font-semibold text-gray-800">{selected.sender_name}</p>
                      <span className={`text-xs px-2 py-0.5 rounded-full ${roleColor[selected.sender_role] || 'bg-gray-100 text-gray-600'}`}>
                        {selected.sender_role}
                      </span>
                    </div>
                    <p className="text-xs text-gray-400">
                      To: {selected.receiver_name} · {new Date(selected.created_at).toLocaleString()}
                    </p>
                  </div>
                </div>

                <div className="flex-1 overflow-y-auto">
                  <p className="text-gray-700 leading-relaxed whitespace-pre-wrap">{selected.body}</p>
                </div>

                <div className="flex gap-3 pt-4 border-t mt-4">
                  <button onClick={() => replyTo(selected)}
                    className="flex items-center gap-2 bg-primary text-white px-5 py-2.5 rounded-xl text-sm font-medium hover:bg-teal transition">
                    <Send size={15} /> Reply
                  </button>
                  <button onClick={(e) => { deleteMsg(selected.id, e); setSelected(null); }}
                    className="flex items-center gap-2 bg-red-50 text-red-600 border border-red-200 px-5 py-2.5 rounded-xl text-sm font-medium hover:bg-red-100 transition">
                    <Trash2 size={15} /> Delete
                  </button>
                </div>
              </div>

            ) : (
              /* Empty state */
              <div className="flex flex-col items-center justify-center h-full text-gray-300">
                <MessageSquare size={64} />
                <p className="mt-4 text-gray-400 text-sm">Select a message to read</p>
                <button onClick={() => setComposing(true)}
                  className="mt-4 flex items-center gap-2 bg-primary text-white px-5 py-2.5 rounded-xl text-sm font-medium hover:bg-teal transition">
                  <Send size={15} /> Compose New Message
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
