import { useState, useEffect } from 'react';
import API from '../api/axios';
import Navbar from '../components/Navbar';
import RiskBadge from '../components/RiskBadge';
import {
  Users, Brain, FileText, ShieldCheck,
  UserCheck, UserX, RefreshCw, TrendingUp,
  Activity, AlertTriangle, CheckCircle
} from 'lucide-react';

const TABS = ['Dashboard', 'Users', 'Predictions', 'Audit Logs'];

export default function AdminDashboard() {
  const [activeTab, setActiveTab] = useState('Dashboard');
  const [stats, setStats] = useState(null);
  const [statsLoading, setStatsLoading] = useState(true);
  const [statsError, setStatsError] = useState('');
  const [users, setUsers] = useState([]);
  const [predictions, setPredictions] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);
  const [roleFilter, setRoleFilter] = useState('');
  const [toggling, setToggling] = useState(null);

  // Always fetch stats on mount
  useEffect(() => { fetchStats(); }, []);

  useEffect(() => {
    if (activeTab === 'Users') fetchUsers(roleFilter);
    if (activeTab === 'Predictions') fetchPredictions();
    if (activeTab === 'Audit Logs') fetchAuditLogs();
  }, [activeTab]);

  const fetchStats = async () => {
    setStatsLoading(true);
    setStatsError('');
    try {
      const r = await API.get('/admin/dashboard');
      setStats(r.data);
    } catch (e) {
      setStatsError(e.response?.data?.detail || 'Failed to load dashboard');
    }
    setStatsLoading(false);
  };

  const fetchUsers = async (filterRole = '') => {
    try {
      const url = filterRole ? `/admin/users?role=${filterRole}` : '/admin/users';
      const r = await API.get(url);
      setUsers(r.data);
    } catch {}
  };

  const fetchPredictions = async () => {
    try { const r = await API.get('/admin/predictions'); setPredictions(r.data); } catch {}
  };

  const fetchAuditLogs = async () => {
    try { const r = await API.get('/admin/audit-logs'); setAuditLogs(r.data); } catch {}
  };

  const toggleUser = async (id) => {
    setToggling(id);
    try {
      const r = await API.put(`/admin/users/${id}/toggle`);
      fetchUsers(roleFilter);
      alert(r.data.message);
    } catch (e) {
      alert(e.response?.data?.detail || 'Failed to toggle user');
    }
    setToggling(null);
  };

  const roleColor = {
    admin: 'bg-purple-100 text-purple-700',
    doctor: 'bg-blue-100 text-blue-700',
    patient: 'bg-green-100 text-green-700',
    pharmacist: 'bg-orange-100 text-orange-700'
  };

  const actionColor = {
    LOGIN: 'text-green-600', LOGIN_FAIL: 'text-red-600',
    REGISTER: 'text-blue-600', PREDICT: 'text-purple-600',
    CREATE_PRESCRIPTION: 'text-teal-600', VIEW_PATIENT: 'text-gray-600'
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar title="Admin Dashboard" />

      {/* Tab Bar */}
      <div className="bg-white border-b px-6">
        <div className="max-w-7xl mx-auto flex gap-1">
          {TABS.map(t => (
            <button key={t} onClick={() => setActiveTab(t)}
              className={`px-5 py-4 text-sm font-medium border-b-2 transition-colors ${
                activeTab === t ? 'border-turquoise text-turquoise' : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}>{t}</button>
          ))}
        </div>
      </div>

      <div className="max-w-7xl mx-auto p-6">

        {/* ── DASHBOARD ── */}
        {activeTab === 'Dashboard' && (
          <div className="space-y-6">
            {statsLoading && (
              <div className="flex items-center justify-center py-20">
                <div className="w-10 h-10 border-4 border-turquoise border-t-transparent rounded-full animate-spin" />
              </div>
            )}

            {statsError && (
              <div className="bg-red-50 border border-red-200 text-red-700 px-5 py-4 rounded-2xl flex items-center gap-3">
                <AlertTriangle size={20} />
                <div>
                  <p className="font-semibold">Failed to load dashboard</p>
                  <p className="text-sm">{statsError}</p>
                </div>
                <button onClick={fetchStats} className="ml-auto flex items-center gap-1 text-sm underline">
                  <RefreshCw size={14} /> Retry
                </button>
              </div>
            )}

            {stats && !statsLoading && (
              <>
                {/* Stat Cards */}
                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
                  {[
                    { label: 'Total Users',    value: stats.stats.total_users,         icon: '👥', bg: 'bg-blue-50',   text: 'text-blue-700' },
                    { label: 'Doctors',        value: stats.stats.total_doctors,       icon: '🩺', bg: 'bg-teal-50',   text: 'text-teal-700' },
                    { label: 'Patients',       value: stats.stats.total_patients,      icon: '🏥', bg: 'bg-green-50',  text: 'text-green-700' },
                    { label: 'Pharmacists',    value: stats.stats.total_pharmacists,   icon: '💊', bg: 'bg-orange-50', text: 'text-orange-700' },
                    { label: 'AI Predictions', value: stats.stats.total_predictions,   icon: '🧠', bg: 'bg-purple-50', text: 'text-purple-700' },
                    { label: 'Prescriptions',  value: stats.stats.total_prescriptions, icon: '📋', bg: 'bg-pink-50',   text: 'text-pink-700' },
                  ].map(s => (
                    <div key={s.label} className={`${s.bg} rounded-2xl p-4`}>
                      <div className="text-2xl mb-2">{s.icon}</div>
                      <div className={`text-3xl font-bold ${s.text}`}>{s.value}</div>
                      <div className="text-xs text-gray-500 mt-1">{s.label}</div>
                    </div>
                  ))}
                </div>

                {/* AI Performance + Risk Distribution */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {/* AI Performance */}
                  <div className="bg-white rounded-2xl shadow p-6">
                    <h3 className="font-bold text-primary mb-5 flex items-center gap-2">
                      <Brain size={18} className="text-turquoise" /> AI Model Performance
                    </h3>
                    <div className="space-y-4">
                      <div className="flex justify-between items-center py-2 border-b border-gray-100">
                        <span className="text-sm text-gray-600">Total Feedback Received</span>
                        <span className="font-bold text-gray-800 text-lg">{stats.ai_performance.total_feedback}</span>
                      </div>
                      <div className="flex justify-between items-center py-2 border-b border-gray-100">
                        <span className="text-sm text-gray-600 flex items-center gap-1">
                          <CheckCircle size={14} className="text-green-500" /> Correct Predictions
                        </span>
                        <span className="font-bold text-green-600 text-lg">{stats.ai_performance.correct_predictions}</span>
                      </div>
                      <div className="flex justify-between items-center py-2 border-b border-gray-100">
                        <span className="text-sm text-gray-600 flex items-center gap-1">
                          <AlertTriangle size={14} className="text-red-500" /> Incorrect Predictions
                        </span>
                        <span className="font-bold text-red-500 text-lg">{stats.ai_performance.incorrect_predictions}</span>
                      </div>
                      <div className="pt-2">
                        <div className="flex justify-between items-center mb-2">
                          <span className="text-sm font-semibold text-gray-700 flex items-center gap-1">
                            <TrendingUp size={14} className="text-turquoise" /> Model Accuracy
                          </span>
                          <span className="font-bold text-primary text-xl">{stats.ai_performance.model_accuracy}%</span>
                        </div>
                        <div className="w-full bg-gray-100 rounded-full h-3">
                          <div className="bg-gradient-to-r from-turquoise to-teal h-3 rounded-full transition-all"
                            style={{ width: `${stats.ai_performance.model_accuracy || 0}%` }} />
                        </div>
                        {stats.ai_performance.total_feedback === 0 && (
                          <p className="text-xs text-gray-400 mt-2">No doctor feedback yet — accuracy will appear after doctors rate predictions</p>
                        )}
                      </div>
                    </div>
                  </div>

                  {/* Risk Distribution */}
                  <div className="bg-white rounded-2xl shadow p-6">
                    <h3 className="font-bold text-primary mb-5 flex items-center gap-2">
                      <Activity size={18} className="text-orange-500" /> Risk Distribution
                    </h3>
                    {stats.stats.total_predictions === 0 ? (
                      <div className="flex flex-col items-center justify-center h-40 text-gray-300">
                        <Brain size={40} />
                        <p className="mt-2 text-sm text-gray-400">No predictions yet</p>
                      </div>
                    ) : (
                      <div className="space-y-4">
                        {[
                          { label: 'Emergency', value: stats.risk_distribution.emergency, color: 'bg-red-500',    text: 'text-red-600' },
                          { label: 'High',      value: stats.risk_distribution.high,      color: 'bg-orange-500', text: 'text-orange-600' },
                          { label: 'Medium',    value: stats.risk_distribution.medium,    color: 'bg-yellow-500', text: 'text-yellow-600' },
                          { label: 'Low',       value: stats.risk_distribution.low,       color: 'bg-green-500',  text: 'text-green-600' },
                        ].map(r => {
                          const total = stats.stats.total_predictions || 1;
                          const pct = Math.round((r.value / total) * 100);
                          return (
                            <div key={r.label}>
                              <div className="flex justify-between text-sm mb-1.5">
                                <span className={`font-medium ${r.text}`}>{r.label}</span>
                                <span className="text-gray-600 font-medium">{r.value} cases ({pct}%)</span>
                              </div>
                              <div className="w-full bg-gray-100 rounded-full h-2.5">
                                <div className={`${r.color} h-2.5 rounded-full transition-all`}
                                  style={{ width: `${pct}%` }} />
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    )}
                  </div>
                </div>

                {/* Quick actions */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  {[
                    { label: 'Manage Users',    tab: 'Users',       icon: '👥', color: 'bg-blue-600' },
                    { label: 'View Predictions',tab: 'Predictions', icon: '🧠', color: 'bg-purple-600' },
                    { label: 'Audit Logs',      tab: 'Audit Logs',  icon: '🔐', color: 'bg-gray-700' },
                    { label: 'Refresh Stats',   tab: null,          icon: '🔄', color: 'bg-teal-600' },
                  ].map(a => (
                    <button key={a.label}
                      onClick={() => a.tab ? setActiveTab(a.tab) : fetchStats()}
                      className={`${a.color} text-white rounded-2xl p-4 text-left hover:opacity-90 transition`}>
                      <div className="text-2xl mb-2">{a.icon}</div>
                      <div className="font-semibold text-sm">{a.label}</div>
                    </button>
                  ))}
                </div>
              </>
            )}
          </div>
        )}

        {/* ── USERS ── */}
        {activeTab === 'Users' && (
          <div className="bg-white rounded-2xl shadow">
            <div className="p-5 border-b flex items-center justify-between flex-wrap gap-3">
              <h2 className="font-bold text-primary flex items-center gap-2">
                <Users size={18} /> All Users ({users.length})
              </h2>
              <div className="flex gap-2 flex-wrap">
                {['', 'doctor', 'patient', 'pharmacist', 'admin'].map(r => (
                  <button key={r}
                    onClick={() => { setRoleFilter(r); fetchUsers(r); }}
                    className={`px-3 py-1.5 rounded-lg text-xs font-medium transition ${
                      roleFilter === r ? 'bg-primary text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                    }`}>{r || 'All'}</button>
                ))}
                <button onClick={() => fetchUsers(roleFilter)}
                  className="p-1.5 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100">
                  <RefreshCw size={15} />
                </button>
              </div>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-gray-50 text-gray-500 text-xs uppercase">
                  <tr>
                    <th className="px-5 py-3 text-left">User</th>
                    <th className="px-5 py-3 text-left">Role</th>
                    <th className="px-5 py-3 text-left">Specialization</th>
                    <th className="px-5 py-3 text-left">Phone</th>
                    <th className="px-5 py-3 text-left">Status</th>
                    <th className="px-5 py-3 text-left">Joined</th>
                    <th className="px-5 py-3 text-left">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {users.map(u => (
                    <tr key={u.id} className="hover:bg-gray-50">
                      <td className="px-5 py-3">
                        <div className="font-medium text-gray-800">{u.full_name}</div>
                        <div className="text-xs text-gray-400">{u.email}</div>
                      </td>
                      <td className="px-5 py-3">
                        <span className={`text-xs px-2 py-1 rounded-full font-medium ${roleColor[u.role] || 'bg-gray-100 text-gray-600'}`}>
                          {u.role}
                        </span>
                      </td>
                      <td className="px-5 py-3 text-gray-500 text-xs">{u.specialization || '—'}</td>
                      <td className="px-5 py-3 text-gray-500 text-xs">{u.phone || '—'}</td>
                      <td className="px-5 py-3">
                        <span className={`text-xs px-2 py-1 rounded-full font-medium ${u.is_active ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-600'}`}>
                          {u.is_active ? '● Active' : '● Inactive'}
                        </span>
                      </td>
                      <td className="px-5 py-3 text-xs text-gray-400">
                        {u.created_at ? new Date(u.created_at).toLocaleDateString() : '—'}
                      </td>
                      <td className="px-5 py-3">
                        {u.role !== 'admin' ? (
                          <button onClick={() => toggleUser(u.id)} disabled={toggling === u.id}
                            className={`flex items-center gap-1 text-xs font-medium px-3 py-1.5 rounded-lg transition disabled:opacity-50 ${
                              u.is_active
                                ? 'bg-red-50 text-red-600 hover:bg-red-100'
                                : 'bg-green-50 text-green-600 hover:bg-green-100'
                            }`}>
                            {toggling === u.id ? '...' : u.is_active
                              ? <><UserX size={12} /> Deactivate</>
                              : <><UserCheck size={12} /> Activate</>}
                          </button>
                        ) : (
                          <span className="text-xs text-gray-300">Protected</span>
                        )}
                      </td>
                    </tr>
                  ))}
                  {users.length === 0 && (
                    <tr><td colSpan={7} className="text-center py-10 text-gray-400">No users found</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* ── PREDICTIONS ── */}
        {activeTab === 'Predictions' && (
          <div className="bg-white rounded-2xl shadow">
            <div className="p-5 border-b flex items-center justify-between">
              <h2 className="font-bold text-primary flex items-center gap-2">
                <Brain size={18} /> All AI Predictions ({predictions.length})
              </h2>
              <button onClick={fetchPredictions} className="text-gray-400 hover:text-gray-600 p-1.5 rounded-lg hover:bg-gray-100">
                <RefreshCw size={16} />
              </button>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-gray-50 text-gray-500 text-xs uppercase">
                  <tr>
                    <th className="px-5 py-3 text-left">Disease</th>
                    <th className="px-5 py-3 text-left">Confidence</th>
                    <th className="px-5 py-3 text-left">Risk</th>
                    <th className="px-5 py-3 text-left">Symptoms</th>
                    <th className="px-5 py-3 text-left">Feedback</th>
                    <th className="px-5 py-3 text-left">Date</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {predictions.map(p => (
                    <tr key={p.id} className="hover:bg-gray-50">
                      <td className="px-5 py-3 font-medium text-gray-800 max-w-[180px]">
                        <p className="truncate">{p.predicted_disease}</p>
                      </td>
                      <td className="px-5 py-3">
                        <div className="flex items-center gap-2">
                          <div className="w-16 bg-gray-100 rounded-full h-1.5">
                            <div className="bg-turquoise h-1.5 rounded-full" style={{ width: `${p.confidence}%` }} />
                          </div>
                          <span className="text-xs text-gray-600 font-medium">{p.confidence}%</span>
                        </div>
                      </td>
                      <td className="px-5 py-3"><RiskBadge level={p.risk_level} /></td>
                      <td className="px-5 py-3 text-xs text-gray-500 max-w-[200px]">
                        <p className="truncate">{p.input_symptoms}</p>
                      </td>
                      <td className="px-5 py-3">
                        {p.doctor_feedback ? (
                          <span className={`text-xs px-2 py-1 rounded-full font-medium ${
                            p.doctor_feedback === 'correct' ? 'bg-green-100 text-green-700' :
                            p.doctor_feedback === 'incorrect' ? 'bg-red-100 text-red-600' : 'bg-yellow-100 text-yellow-700'
                          }`}>{p.doctor_feedback}</span>
                        ) : <span className="text-xs text-gray-300">Pending</span>}
                      </td>
                      <td className="px-5 py-3 text-xs text-gray-400 whitespace-nowrap">
                        {new Date(p.created_at).toLocaleDateString()}
                      </td>
                    </tr>
                  ))}
                  {predictions.length === 0 && (
                    <tr><td colSpan={6} className="text-center py-10 text-gray-400">No predictions yet</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* ── AUDIT LOGS ── */}
        {activeTab === 'Audit Logs' && (
          <div className="bg-white rounded-2xl shadow">
            <div className="p-5 border-b flex items-center justify-between">
              <h2 className="font-bold text-primary flex items-center gap-2">
                <ShieldCheck size={18} /> Audit Logs ({auditLogs.length})
              </h2>
              <button onClick={fetchAuditLogs} className="text-gray-400 hover:text-gray-600 p-1.5 rounded-lg hover:bg-gray-100">
                <RefreshCw size={16} />
              </button>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-gray-50 text-gray-500 text-xs uppercase">
                  <tr>
                    <th className="px-5 py-3 text-left">Action</th>
                    <th className="px-5 py-3 text-left">User</th>
                    <th className="px-5 py-3 text-left">Role</th>
                    <th className="px-5 py-3 text-left">IP Address</th>
                    <th className="px-5 py-3 text-left">Status</th>
                    <th className="px-5 py-3 text-left">Details</th>
                    <th className="px-5 py-3 text-left">Time</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {auditLogs.map(l => (
                    <tr key={l.id} className="hover:bg-gray-50">
                      <td className="px-5 py-3">
                        <span className={`font-mono text-xs font-bold ${actionColor[l.action] || 'text-gray-600'}`}>
                          {l.action}
                        </span>
                      </td>
                      <td className="px-5 py-3 text-xs text-gray-600">{l.user_email || '—'}</td>
                      <td className="px-5 py-3">
                        {l.user_role && (
                          <span className={`text-xs px-2 py-0.5 rounded-full ${roleColor[l.user_role] || 'bg-gray-100 text-gray-600'}`}>
                            {l.user_role}
                          </span>
                        )}
                      </td>
                      <td className="px-5 py-3 text-xs font-mono text-gray-500">{l.ip_address || '—'}</td>
                      <td className="px-5 py-3">
                        <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${
                          l.status === 'success' ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-600'
                        }`}>{l.status}</span>
                      </td>
                      <td className="px-5 py-3 text-xs text-gray-400 max-w-[200px]">
                        <p className="truncate">{l.details || '—'}</p>
                      </td>
                      <td className="px-5 py-3 text-xs text-gray-400 whitespace-nowrap">
                        {new Date(l.created_at).toLocaleString()}
                      </td>
                    </tr>
                  ))}
                  {auditLogs.length === 0 && (
                    <tr><td colSpan={7} className="text-center py-10 text-gray-400">No audit logs yet</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
