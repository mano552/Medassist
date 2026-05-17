import { useState, useEffect } from 'react';
import { Stethoscope, LogOut, User, Bell, MessageSquare } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import API from '../api/axios';
import MessagesPanel from './MessagesPanel';

export default function Navbar({ title }) {
  const navigate = useNavigate();
  const fullName = localStorage.getItem('full_name') || 'User';
  const role = localStorage.getItem('role') || '';
  const [unread, setUnread] = useState(0);
  const [showMessages, setShowMessages] = useState(false);

  const roleColors = {
    doctor: 'bg-blue-600',
    patient: 'bg-green-600',
    admin: 'bg-purple-600',
    pharmacist: 'bg-orange-600',
  };

  useEffect(() => {
    fetchUnread();
    // Poll every 30 seconds
    const interval = setInterval(fetchUnread, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchUnread = async () => {
    try {
      const r = await API.get('/messages/unread-count');
      setUnread(r.data.unread || 0);
    } catch {}
  };

  const logout = () => {
    localStorage.clear();
    navigate('/');
  };

  return (
    <>
      <nav className="bg-primary text-white px-6 py-4 shadow-lg">
        <div className="max-w-7xl mx-auto flex justify-between items-center">
          <div className="flex items-center gap-3">
            <div className="bg-white/10 p-2 rounded-xl">
              <Stethoscope size={24} />
            </div>
            <div>
              <h1 className="text-xl font-bold leading-none">MedAssist</h1>
              <p className="text-frost text-xs">{title}</p>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {/* Notifications */}
            <button className="relative bg-white/10 p-2 rounded-xl hover:bg-white/20 transition">
              <Bell size={18} />
            </button>

            {/* Messages */}
            <button
              onClick={() => { setShowMessages(true); setUnread(0); }}
              className="relative bg-white/10 p-2 rounded-xl hover:bg-white/20 transition">
              <MessageSquare size={18} />
              {unread > 0 && (
                <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs w-5 h-5 rounded-full flex items-center justify-center font-bold">
                  {unread > 9 ? '9+' : unread}
                </span>
              )}
            </button>

            {/* User info */}
            <div className="flex items-center gap-2 bg-white/10 px-4 py-2 rounded-xl">
              <div className={`w-7 h-7 ${roleColors[role] || 'bg-gray-500'} rounded-full flex items-center justify-center`}>
                <User size={14} />
              </div>
              <div className="hidden sm:block">
                <p className="text-sm font-medium leading-none">{fullName}</p>
                <p className="text-frost text-xs capitalize">{role}</p>
              </div>
            </div>

            {/* Logout */}
            <button onClick={logout}
              className="bg-red-500/80 hover:bg-red-600 p-2 rounded-xl transition"
              title="Logout">
              <LogOut size={18} />
            </button>
          </div>
        </div>
      </nav>

      {/* Messages Panel */}
      {showMessages && (
        <MessagesPanel onClose={() => { setShowMessages(false); fetchUnread(); }} />
      )}
    </>
  );
}
