import { useState, useEffect } from 'react';
import API from '../api/axios';
import Navbar from '../components/Navbar';
import RiskBadge from '../components/RiskBadge';
import {
  Brain, FileText, Calendar, User, Activity,
  Pill, Search, ChevronDown, ChevronUp, AlertCircle
} from 'lucide-react';

const TABS = ['AI Symptom Check', 'My Prescriptions', 'My Appointments', 'My Profile'];

export default function PatientDashboard() {
  const [activeTab, setActiveTab] = useState('AI Symptom Check');
  const [symptoms, setSymptoms] = useState('');
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [prescriptions, setPrescriptions] = useState([]);
  const [appointments, setAppointments] = useState([]);
  const [profile, setProfile] = useState(null);
  const [history, setHistory] = useState([]);
  const [suggestions, setSuggestions] = useState([]);
  const [searchQ, setSearchQ] = useState('');
  const [expandedPresc, setExpandedPresc] = useState(null);

  const fetchPrescriptions = async () => {
    try { const r = await API.get('/prescriptions/my'); setPrescriptions(r.data.prescriptions || []); } catch (e) { void e; }
  };
  const fetchAppointments = async () => {
    try { const r = await API.get('/appointments/my'); setAppointments(r.data.appointments || []); } catch (e) { void e; }
  };
  const fetchProfile = async () => {
    try { const r = await API.get('/patients/me'); setProfile(r.data); } catch (e) { void e; }
  };
  const fetchHistory = async () => {
    try { const r = await API.get('/ai/predictions'); setHistory(r.data.predictions || []); } catch (e) { void e; }
  };
  
  useEffect(() => {
    // keep effects pure: run async work inside an IIFE
    (async () => {
      await fetchPrescriptions();
      await fetchAppointments();
      await fetchProfile();
      await fetchHistory();
    })();
  }, []);

  const handlePredict = async () => {
    if (!symptoms.trim()) return;
    setLoading(true); setPrediction(null);
    try {
      const list = symptoms.split(',').map(s => s.trim()).filter(Boolean);
      const r = await API.post('/ai/predict', { symptoms: list });
      setPrediction(r.data.data);
    } catch (e) { alert(e.response?.data?.detail || 'Prediction failed'); }
    setLoading(false);
  };

  const searchSymptoms = async (q) => {
    if (q.length < 2) { setSuggestions([]); return; }
    try { const r = await API.get(`/ai/symptoms?search=${q}`); setSuggestions(r.data.symptoms.slice(0, 8)); } catch (e) { void e; }
  };

  const addSymptom = (s) => {
    const cur = symptoms.split(',').map(x => x.trim()).filter(Boolean);
    if (!cur.includes(s)) setSymptoms(cur.length ? cur.join(', ') + ', ' + s : s);
    setSuggestions([]); setSearchQ('');
  };

  const riskBg = { Emergency: 'bg-red-600', High: 'bg-orange-500', Medium: 'bg-yellow-500', Low: 'bg-green-500' };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar title="Patient Dashboard" />

      {/* Tab Bar */}
      <div className="bg-white border-b px-6">
        <div className="max-w-5xl mx-auto flex gap-1 overflow-x-auto">
          {TABS.map(t => (
            <button key={t} onClick={() => setActiveTab(t)}
              className={`px-4 py-4 text-sm font-medium border-b-2 whitespace-nowrap transition-colors ${
                activeTab === t ? 'border-turquoise text-turquoise' : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}>{t}</button>
          ))}
        </div>
      </div>

      <div className="max-w-5xl mx-auto p-6">

        {/* ── AI SYMPTOM CHECK ── */}
        {activeTab === 'AI Symptom Check' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Input */}
              <div className="bg-white rounded-2xl shadow p-6">
                <h2 className="text-lg font-bold text-primary mb-4 flex items-center gap-2">
                  <Brain className="text-turquoise" size={20} /> Check Your Symptoms
                </h2>

                {/* Search */}
                <div className="relative mb-3">
                  <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                  <input type="text" placeholder="Search symptom..." value={searchQ}
                    onChange={e => { setSearchQ(e.target.value); searchSymptoms(e.target.value); }}
                    className="w-full pl-9 pr-4 py-2.5 border-2 border-gray-200 rounded-xl text-sm focus:outline-none focus:border-turquoise" />
                  {suggestions.length > 0 && (
                    <div className="absolute z-10 w-full bg-white border border-gray-200 rounded-xl shadow-lg mt-1">
                      {suggestions.map(s => (
                        <button key={s} onClick={() => addSymptom(s)}
                          className="w-full text-left px-4 py-2 text-sm hover:bg-cyan/20 capitalize">
                          {s.replace(/_/g, ' ')}
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                <textarea rows={5}
                  className="w-full border-2 border-gray-200 rounded-xl p-4 text-sm focus:outline-none focus:border-turquoise resize-none"
                  placeholder="fever, cough, headache, body_pain..."
                  value={symptoms} onChange={e => setSymptoms(e.target.value)} />
                <p className="text-xs text-gray-400 mt-1">Separate with commas. Use underscore for multi-word symptoms.</p>

                <button onClick={handlePredict} disabled={loading || !symptoms.trim()}
                  className="mt-4 w-full bg-turquoise hover:bg-teal text-white py-3 rounded-xl font-semibold transition disabled:opacity-50">
                  {loading ? (
                    <span className="flex items-center justify-center gap-2">
                      <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                      Analyzing...
                    </span>
                  ) : 'Analyze Symptoms'}
                </button>

                <div className="mt-4 p-3 bg-yellow-50 border border-yellow-200 rounded-xl flex gap-2">
                  <AlertCircle size={16} className="text-yellow-600 shrink-0 mt-0.5" />
                  <p className="text-xs text-yellow-700">This AI tool is for informational purposes only. Always consult a qualified doctor for medical advice.</p>
                </div>
              </div>

              {/* Result */}
              <div className="bg-white rounded-2xl shadow p-6">
                <h2 className="text-lg font-bold text-primary mb-4 flex items-center gap-2">
                  <Activity className="text-turquoise" size={20} /> AI Result
                </h2>
                {prediction ? (
                  <div className="space-y-4">
                    <div className={`${riskBg[prediction.risk_level]} text-white rounded-xl p-4`}>
                      <p className="text-xs opacity-75 mb-1">Predicted Condition</p>
                      <p className="text-xl font-bold">{prediction.predicted_disease}</p>
                      <div className="flex gap-2 mt-2 flex-wrap">
                        <span className="bg-white/20 text-xs px-2 py-0.5 rounded-full">{prediction.confidence}% confidence</span>
                        <span className="bg-white/20 text-xs px-2 py-0.5 rounded-full">{prediction.risk_level} Risk</span>
                      </div>
                    </div>

                    <div className="bg-cyan/10 rounded-xl p-3">
                      <p className="text-xs text-gray-500">Suggested Department</p>
                      <p className="font-semibold text-primary">{prediction.recommended_department}</p>
                    </div>

                    {prediction.recommended_medicines?.length > 0 && (
                      <div>
                        <p className="text-xs font-medium text-gray-600 mb-2 flex items-center gap-1"><Pill size={13} /> Possible Medicines</p>
                        <div className="flex flex-wrap gap-1.5">
                          {prediction.recommended_medicines.map((m, i) => (
                            <span key={i} className="bg-teal/10 text-teal text-xs px-2.5 py-1 rounded-full border border-teal/20">
                              {m.name || m}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    {prediction.top_predictions?.length > 1 && (
                      <div>
                        <p className="text-xs font-medium text-gray-600 mb-2">Other Possibilities</p>
                        {prediction.top_predictions.slice(1, 3).map((p, i) => (
                          <div key={i} className="flex justify-between text-sm bg-gray-50 rounded-lg px-3 py-2 mb-1">
                            <span className="text-gray-700">{p.disease}</span>
                            <span className="text-gray-400 text-xs">{p.probability}%</span>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                ) : (
                  <div className="h-64 flex flex-col items-center justify-center text-gray-300">
                    <Brain size={56} />
                    <p className="mt-3 text-gray-400 text-sm">Enter symptoms to get analysis</p>
                  </div>
                )}
              </div>
            </div>

            {/* History */}
            {history.length > 0 && (
              <div className="bg-white rounded-2xl shadow p-5">
                <h3 className="font-bold text-primary mb-3 text-sm">Recent Checks</h3>
                <div className="space-y-2">
                  {history.slice(0, 5).map(h => (
                    <div key={h.id} className="flex items-center justify-between bg-gray-50 rounded-xl px-4 py-3">
                      <div>
                        <p className="font-medium text-sm text-gray-800">{h.predicted_disease}</p>
                        <p className="text-xs text-gray-400">{h.input_symptoms?.slice(0, 50)}...</p>
                      </div>
                      <div className="text-right">
                        <RiskBadge level={h.risk_level} />
                        <p className="text-xs text-gray-400 mt-1">{new Date(h.created_at).toLocaleDateString()}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* ── MY PRESCRIPTIONS ── */}
        {activeTab === 'My Prescriptions' && (
          <div className="space-y-4">
            <h2 className="text-lg font-bold text-primary flex items-center gap-2">
              <FileText size={20} /> My Prescriptions ({prescriptions.length})
            </h2>
            {prescriptions.length === 0 ? (
              <div className="bg-white rounded-2xl shadow p-12 text-center text-gray-400">
                <FileText size={48} className="mx-auto mb-3 opacity-30" />
                <p>No prescriptions yet</p>
              </div>
            ) : prescriptions.map(p => (
              <div key={p.id} className="bg-white rounded-2xl shadow overflow-hidden">
                <button className="w-full px-5 py-4 flex items-center justify-between hover:bg-gray-50 transition"
                  onClick={() => setExpandedPresc(expandedPresc === p.id ? null : p.id)}>
                  <div className="text-left">
                    <p className="font-semibold text-gray-800">{p.diagnosis}</p>
                    <p className="text-xs text-gray-400">Dr. {p.doctor_name} · {new Date(p.created_at).toLocaleDateString()}</p>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className={`text-xs px-3 py-1 rounded-full font-medium ${
                      p.status === 'dispensed' ? 'bg-green-100 text-green-700' : 'bg-blue-100 text-blue-700'
                    }`}>{p.status}</span>
                    {expandedPresc === p.id ? <ChevronUp size={16} className="text-gray-400" /> : <ChevronDown size={16} className="text-gray-400" />}
                  </div>
                </button>
                {expandedPresc === p.id && (
                  <div className="px-5 pb-5 border-t border-gray-100">
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-4">
                      {p.medicines.map((m, i) => (
                        <div key={i} className="bg-gray-50 rounded-xl p-3">
                          <p className="font-medium text-sm text-gray-800">{m.name}</p>
                          <p className="text-xs text-gray-500 mt-0.5">{m.dosage} · {m.frequency} · {m.days} days</p>
                          {m.instructions && <p className="text-xs text-teal mt-1">{m.instructions}</p>}
                        </div>
                      ))}
                    </div>
                    {p.instructions && (
                      <div className="mt-3 bg-yellow-50 border border-yellow-100 rounded-xl px-4 py-2 text-xs text-yellow-800">
                        📋 {p.instructions}
                      </div>
                    )}
                    {p.follow_up_date && (
                      <p className="mt-2 text-xs text-gray-500">Follow-up: <strong>{p.follow_up_date}</strong></p>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}

        {/* ── MY APPOINTMENTS ── */}
        {activeTab === 'My Appointments' && (
          <div className="space-y-4">
            <h2 className="text-lg font-bold text-primary flex items-center gap-2">
              <Calendar size={20} /> My Appointments ({appointments.length})
            </h2>
            {appointments.length === 0 ? (
              <div className="bg-white rounded-2xl shadow p-12 text-center text-gray-400">
                <Calendar size={48} className="mx-auto mb-3 opacity-30" />
                <p>No appointments scheduled</p>
              </div>
            ) : appointments.map(a => (
              <div key={a.id} className="bg-white rounded-2xl shadow px-5 py-4 flex items-center justify-between">
                <div>
                  <p className="font-semibold text-gray-800">Dr. {a.doctor_name}</p>
                  <p className="text-xs text-gray-400">{a.department} · {a.reason}</p>
                </div>
                <div className="text-right">
                  <p className="font-medium text-sm text-gray-700">{a.appointment_date}</p>
                  <p className="text-xs text-gray-400">{a.appointment_time}</p>
                  <span className={`text-xs px-2 py-0.5 rounded-full ${
                    a.status === 'completed' ? 'bg-green-100 text-green-700' :
                    a.status === 'cancelled' ? 'bg-red-100 text-red-700' : 'bg-blue-100 text-blue-700'
                  }`}>{a.status}</span>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* ── MY PROFILE ── */}
        {activeTab === 'My Profile' && (
          <div className="bg-white rounded-2xl shadow p-6 max-w-xl">
            <h2 className="text-lg font-bold text-primary mb-5 flex items-center gap-2">
              <User size={20} /> My Profile
            </h2>
            {profile ? (
              <div className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  {[
                    { label: 'Full Name', value: profile.full_name },
                    { label: 'Email', value: profile.email },
                    { label: 'Phone', value: profile.phone || '—' },
                    { label: 'Gender', value: profile.gender || '—' },
                    { label: 'Blood Group', value: profile.blood_group || '—' },
                    { label: 'Age', value: profile.age || '—' },
                    { label: 'BP Level', value: profile.bp_level || '—' },
                    { label: 'Cholesterol', value: profile.cholesterol || '—' },
                  ].map(f => (
                    <div key={f.label} className="bg-gray-50 rounded-xl p-3">
                      <p className="text-xs text-gray-400">{f.label}</p>
                      <p className="font-medium text-gray-800 text-sm mt-0.5">{f.value}</p>
                    </div>
                  ))}
                </div>
                {profile.allergies && (
                  <div className="bg-red-50 border border-red-100 rounded-xl p-3">
                    <p className="text-xs text-red-500 font-medium">⚠ Allergies</p>
                    <p className="text-sm text-red-700 mt-0.5">{profile.allergies}</p>
                  </div>
                )}
                {profile.medical_history && (
                  <div className="bg-blue-50 border border-blue-100 rounded-xl p-3">
                    <p className="text-xs text-blue-500 font-medium">Medical History</p>
                    <p className="text-sm text-blue-700 mt-0.5">{profile.medical_history}</p>
                  </div>
                )}
              </div>
            ) : (
              <p className="text-gray-400 text-sm">Loading profile...</p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
