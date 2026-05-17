import { useState, useEffect } from 'react';
import API from '../api/axios';
import Navbar from '../components/Navbar';
import RiskBadge from '../components/RiskBadge';
import PrescriptionModal from '../components/PrescriptionModal';
import {
  Activity, Users, FileText, Calendar, Brain,
  ChevronRight, Pill, AlertTriangle, CheckCircle, XCircle, Search
} from 'lucide-react';

const TABS = ['AI Diagnosis', 'Patients', 'Prescriptions', 'Appointments'];

export default function DoctorDashboard() {
  const [activeTab, setActiveTab] = useState('AI Diagnosis');
  const [symptoms, setSymptoms] = useState('');
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [patients, setPatients] = useState([]);
  const [prescriptions, setPrescriptions] = useState([]);
  const [appointments, setAppointments] = useState([]);
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [showPrescModal, setShowPrescModal] = useState(false);
  const [feedbackSent, setFeedbackSent] = useState(false);
  const [symptomSuggestions, setSymptomSuggestions] = useState([]);
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    fetchPatients();
    fetchAppointments();
  }, []);

  const fetchPatients = async () => {
    try {
      const res = await API.get('/patients/');
      setPatients(res.data);
    } catch {}
  };

  const fetchAppointments = async () => {
    try {
      const res = await API.get('/appointments/my');
      setAppointments(res.data.appointments || []);
    } catch {}
  };

  const fetchPatientPrescriptions = async (patientId) => {
    try {
      const res = await API.get(`/prescriptions/patient/${patientId}`);
      setPrescriptions(res.data.prescriptions || []);
    } catch {}
  };

  const handlePredict = async () => {
    if (!symptoms.trim()) return;
    setLoading(true);
    setPrediction(null);
    setFeedbackSent(false);
    try {
      const symptomList = symptoms.split(',').map(s => s.trim()).filter(Boolean);
      const res = await API.post('/ai/predict', {
        symptoms: symptomList,
        patient_id: selectedPatient?.id || null
      });
      setPrediction(res.data.data);
    } catch (err) {
      alert(err.response?.data?.detail || 'Prediction failed');
    }
    setLoading(false);
  };

  const searchSymptoms = async (q) => {
    if (q.length < 2) { setSymptomSuggestions([]); return; }
    try {
      const res = await API.get(`/ai/symptoms?search=${q}`);
      setSymptomSuggestions(res.data.symptoms.slice(0, 8));
    } catch {}
  };

  const addSymptom = (sym) => {
    const current = symptoms.split(',').map(s => s.trim()).filter(Boolean);
    if (!current.includes(sym)) {
      setSymptoms(current.length ? current.join(', ') + ', ' + sym : sym);
    }
    setSymptomSuggestions([]);
    setSearchQuery('');
  };

  const submitFeedback = async (type) => {
    if (!prediction?.prediction_id) return;
    try {
      await API.post('/ai/feedback', {
        prediction_id: prediction.prediction_id,
        feedback_type: type,
        notes: type === 'incorrect' ? 'Doctor marked as incorrect' : null
      });
      setFeedbackSent(true);
    } catch {}
  };

  const filteredPatients = patients.filter(p =>
    p.full_name?.toLowerCase().includes(searchQuery.toLowerCase()) ||
    p.email?.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const riskColor = {
    Emergency: 'bg-red-600',
    High: 'bg-orange-500',
    Medium: 'bg-yellow-500',
    Low: 'bg-green-500'
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar title="Doctor Dashboard" />

      {/* Tab Bar */}
      <div className="bg-white border-b border-gray-200 px-6">
        <div className="max-w-7xl mx-auto flex gap-1">
          {TABS.map(tab => (
            <button key={tab} onClick={() => setActiveTab(tab)}
              className={`px-5 py-4 text-sm font-medium border-b-2 transition-colors ${
                activeTab === tab
                  ? 'border-turquoise text-turquoise'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}>
              {tab}
            </button>
          ))}
        </div>
      </div>

      <div className="max-w-7xl mx-auto p-6">

        {/* ── AI DIAGNOSIS TAB ── */}
        {activeTab === 'AI Diagnosis' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">

            {/* Input Panel */}
            <div className="bg-white rounded-2xl shadow p-6">
              <h2 className="text-xl font-bold text-primary mb-4 flex items-center gap-2">
                <Brain className="text-turquoise" size={22} /> AI Symptom Checker
              </h2>

              {/* Patient selector */}
              <div className="mb-4">
                <label className="text-sm text-gray-600 mb-1 block">Select Patient (optional)</label>
                <select
                  className="w-full border-2 border-gray-200 rounded-xl p-3 text-sm focus:outline-none focus:border-turquoise"
                  onChange={(e) => {
                    const p = patients.find(pt => pt.id === parseInt(e.target.value));
                    setSelectedPatient(p || null);
                  }}>
                  <option value="">-- Walk-in / No patient --</option>
                  {patients.map(p => (
                    <option key={p.id} value={p.id}>{p.full_name} (ID: {p.id})</option>
                  ))}
                </select>
              </div>

              {/* Symptom search */}
              <div className="mb-3 relative">
                <label className="text-sm text-gray-600 mb-1 block">Search & Add Symptoms</label>
                <div className="relative">
                  <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                  <input
                    type="text"
                    placeholder="Type symptom name..."
                    value={searchQuery}
                    onChange={(e) => { setSearchQuery(e.target.value); searchSymptoms(e.target.value); }}
                    className="w-full pl-9 pr-4 py-3 border-2 border-gray-200 rounded-xl text-sm focus:outline-none focus:border-turquoise"
                  />
                </div>
                {symptomSuggestions.length > 0 && (
                  <div className="absolute z-10 w-full bg-white border border-gray-200 rounded-xl shadow-lg mt-1">
                    {symptomSuggestions.map(s => (
                      <button key={s} onClick={() => addSymptom(s)}
                        className="w-full text-left px-4 py-2 text-sm hover:bg-cyan/20 capitalize">
                        {s.replace(/_/g, ' ')}
                      </button>
                    ))}
                  </div>
                )}
              </div>

              {/* Symptoms textarea */}
              <textarea
                className="w-full h-32 border-2 border-gray-200 rounded-xl p-4 text-sm focus:outline-none focus:border-turquoise resize-none"
                placeholder="fever, cough, headache, fatigue, body_pain..."
                value={symptoms}
                onChange={(e) => setSymptoms(e.target.value)}
              />
              <p className="text-xs text-gray-400 mt-1">Separate symptoms with commas. Use underscore for multi-word: body_pain</p>

              <button onClick={handlePredict} disabled={loading || !symptoms.trim()}
                className="mt-4 w-full bg-turquoise hover:bg-teal text-white py-4 rounded-xl font-semibold transition-all disabled:opacity-50">
                {loading ? (
                  <span className="flex items-center justify-center gap-2">
                    <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></span>
                    Analyzing...
                  </span>
                ) : 'Get AI Prediction'}
              </button>
            </div>

            {/* Result Panel */}
            <div className="bg-white rounded-2xl shadow p-6">
              <h2 className="text-xl font-bold text-primary mb-4 flex items-center gap-2">
                <Activity className="text-turquoise" size={22} /> Prediction Result
              </h2>

              {prediction ? (
                <div className="space-y-4">
                  {/* Disease + Risk */}
                  <div className={`${riskColor[prediction.risk_level]} text-white rounded-xl p-4`}>
                    <p className="text-sm opacity-80 mb-1">Predicted Disease</p>
                    <p className="text-2xl font-bold">{prediction.predicted_disease}</p>
                    <div className="flex items-center gap-3 mt-2">
                      <span className="bg-white/20 px-3 py-1 rounded-full text-sm">
                        {prediction.confidence}% confidence
                      </span>
                      <span className="bg-white/20 px-3 py-1 rounded-full text-sm">
                        {prediction.risk_level} Risk
                      </span>
                    </div>
                  </div>

                  {/* Department */}
                  <div className="bg-cyan/10 rounded-xl p-4">
                    <p className="text-xs text-gray-500 mb-1">Recommended Department</p>
                    <p className="font-semibold text-primary text-lg">{prediction.recommended_department}</p>
                  </div>

                  {/* Top 3 predictions */}
                  {prediction.top_predictions?.length > 1 && (
                    <div>
                      <p className="text-sm font-medium text-gray-600 mb-2">Other Possibilities</p>
                      <div className="space-y-2">
                        {prediction.top_predictions.slice(1).map((p, i) => (
                          <div key={i} className="flex justify-between items-center bg-gray-50 rounded-lg px-3 py-2">
                            <span className="text-sm text-gray-700">{p.disease}</span>
                            <span className="text-xs text-gray-500 font-medium">{p.probability}%</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Medicines */}
                  {prediction.recommended_medicines?.length > 0 && (
                    <div>
                      <p className="text-sm font-medium text-gray-600 mb-2 flex items-center gap-1">
                        <Pill size={14} /> Suggested Medicines
                      </p>
                      <div className="flex flex-wrap gap-2">
                        {prediction.recommended_medicines.map((m, i) => (
                          <span key={i} className="bg-teal/10 text-teal text-xs px-3 py-1 rounded-full border border-teal/20">
                            {m.name || m}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Matched symptoms */}
                  {prediction.matched_symptoms?.length > 0 && (
                    <div>
                      <p className="text-xs text-gray-500 mb-1">Matched Symptoms ({prediction.matched_symptoms.length})</p>
                      <div className="flex flex-wrap gap-1">
                        {prediction.matched_symptoms.map((s, i) => (
                          <span key={i} className="bg-green-50 text-green-700 text-xs px-2 py-0.5 rounded-full">
                            {s.replace(/_/g, ' ')}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Actions */}
                  <div className="flex gap-3 pt-2">
                    <button onClick={() => { setShowPrescModal(true); }}
                      className="flex-1 bg-primary text-white py-3 rounded-xl text-sm font-medium hover:bg-teal transition">
                      Write Prescription
                    </button>
                  </div>

                  {/* Feedback */}
                  {!feedbackSent ? (
                    <div className="border-t pt-3">
                      <p className="text-xs text-gray-500 mb-2">Was this prediction correct?</p>
                      <div className="flex gap-2">
                        <button onClick={() => submitFeedback('correct')}
                          className="flex items-center gap-1 bg-green-50 text-green-700 border border-green-200 px-4 py-2 rounded-lg text-xs hover:bg-green-100 transition">
                          <CheckCircle size={14} /> Correct
                        </button>
                        <button onClick={() => submitFeedback('incorrect')}
                          className="flex items-center gap-1 bg-red-50 text-red-700 border border-red-200 px-4 py-2 rounded-lg text-xs hover:bg-red-100 transition">
                          <XCircle size={14} /> Incorrect
                        </button>
                        <button onClick={() => submitFeedback('partial')}
                          className="flex items-center gap-1 bg-yellow-50 text-yellow-700 border border-yellow-200 px-4 py-2 rounded-lg text-xs hover:bg-yellow-100 transition">
                          <AlertTriangle size={14} /> Partial
                        </button>
                      </div>
                    </div>
                  ) : (
                    <div className="bg-green-50 text-green-700 text-xs px-4 py-2 rounded-lg border border-green-200">
                      ✅ Feedback submitted. Thank you for improving MedAssist AI!
                    </div>
                  )}
                </div>
              ) : (
                <div className="h-80 flex flex-col items-center justify-center text-gray-300">
                  <Brain size={64} />
                  <p className="mt-4 text-gray-400">Enter symptoms to get AI prediction</p>
                </div>
              )}
            </div>
          </div>
        )}

        {/* ── PATIENTS TAB ── */}
        {activeTab === 'Patients' && (
          <div className="bg-white rounded-2xl shadow">
            <div className="p-5 border-b flex items-center justify-between">
              <h2 className="text-lg font-bold text-primary flex items-center gap-2">
                <Users size={20} /> All Patients ({patients.length})
              </h2>
              <div className="relative">
                <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search patients..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-9 pr-4 py-2 border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-turquoise"
                />
              </div>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-gray-50 text-gray-500 text-xs uppercase">
                  <tr>
                    <th className="px-5 py-3 text-left">Patient</th>
                    <th className="px-5 py-3 text-left">Age / Gender</th>
                    <th className="px-5 py-3 text-left">Blood Group</th>
                    <th className="px-5 py-3 text-left">BP / Cholesterol</th>
                    <th className="px-5 py-3 text-left">Allergies</th>
                    <th className="px-5 py-3 text-left">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {filteredPatients.map(p => (
                    <tr key={p.id} className="hover:bg-gray-50 transition">
                      <td className="px-5 py-4">
                        <div className="font-medium text-gray-800">{p.full_name}</div>
                        <div className="text-gray-400 text-xs">{p.email}</div>
                      </td>
                      <td className="px-5 py-4 text-gray-600">{p.age || '—'} / {p.gender || '—'}</td>
                      <td className="px-5 py-4">
                        <span className="bg-red-50 text-red-700 px-2 py-0.5 rounded-full text-xs font-medium">
                          {p.blood_group || '—'}
                        </span>
                      </td>
                      <td className="px-5 py-4 text-gray-600 text-xs">
                        {p.bp_level || '—'} / {p.cholesterol || '—'}
                      </td>
                      <td className="px-5 py-4 text-gray-500 text-xs">{p.allergies || 'None'}</td>
                      <td className="px-5 py-4">
                        <button
                          onClick={() => { setSelectedPatient(p); fetchPatientPrescriptions(p.id); setActiveTab('Prescriptions'); }}
                          className="flex items-center gap-1 text-turquoise hover:text-teal text-xs font-medium">
                          View <ChevronRight size={14} />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {filteredPatients.length === 0 && (
                <div className="text-center py-12 text-gray-400">No patients found</div>
              )}
            </div>
          </div>
        )}

        {/* ── PRESCRIPTIONS TAB ── */}
        {activeTab === 'Prescriptions' && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-primary flex items-center gap-2">
                <FileText size={20} /> Prescriptions
                {selectedPatient && <span className="text-sm font-normal text-gray-500">— {selectedPatient.full_name}</span>}
              </h2>
              {selectedPatient && (
                <button onClick={() => setShowPrescModal(true)}
                  className="bg-turquoise text-white px-4 py-2 rounded-xl text-sm font-medium hover:bg-teal transition">
                  + New Prescription
                </button>
              )}
            </div>

            {prescriptions.length > 0 ? (
              <div className="grid gap-4">
                {prescriptions.map(p => (
                  <div key={p.id} className="bg-white rounded-2xl shadow p-5">
                    <div className="flex justify-between items-start mb-3">
                      <div>
                        <h3 className="font-semibold text-gray-800">{p.diagnosis}</h3>
                        <p className="text-xs text-gray-400">By {p.doctor_name} · {new Date(p.created_at).toLocaleDateString()}</p>
                      </div>
                      <span className={`text-xs px-3 py-1 rounded-full font-medium ${
                        p.status === 'dispensed' ? 'bg-green-100 text-green-700' :
                        p.status === 'active' ? 'bg-blue-100 text-blue-700' : 'bg-gray-100 text-gray-600'
                      }`}>{p.status}</span>
                    </div>
                    <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
                      {p.medicines.map((m, i) => (
                        <div key={i} className="bg-gray-50 rounded-xl p-3">
                          <p className="font-medium text-sm text-gray-800">{m.name}</p>
                          <p className="text-xs text-gray-500">{m.dosage} · {m.frequency} · {m.days} days</p>
                        </div>
                      ))}
                    </div>
                    {p.instructions && (
                      <p className="mt-3 text-xs text-gray-500 bg-yellow-50 px-3 py-2 rounded-lg">
                        📋 {p.instructions}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <div className="bg-white rounded-2xl shadow p-12 text-center text-gray-400">
                <FileText size={48} className="mx-auto mb-3 opacity-30" />
                <p>{selectedPatient ? 'No prescriptions for this patient' : 'Select a patient from the Patients tab'}</p>
              </div>
            )}
          </div>
        )}

        {/* ── APPOINTMENTS TAB ── */}
        {activeTab === 'Appointments' && (
          <div className="bg-white rounded-2xl shadow">
            <div className="p-5 border-b">
              <h2 className="text-lg font-bold text-primary flex items-center gap-2">
                <Calendar size={20} /> My Appointments ({appointments.length})
              </h2>
            </div>
            <div className="divide-y divide-gray-100">
              {appointments.map(a => (
                <div key={a.id} className="px-5 py-4 flex items-center justify-between hover:bg-gray-50">
                  <div>
                    <p className="font-medium text-gray-800">{a.patient_name}</p>
                    <p className="text-xs text-gray-400">{a.department} · {a.reason}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-medium text-gray-700">{a.appointment_date}</p>
                    <p className="text-xs text-gray-400">{a.appointment_time}</p>
                    <span className={`text-xs px-2 py-0.5 rounded-full ${
                      a.status === 'completed' ? 'bg-green-100 text-green-700' :
                      a.status === 'cancelled' ? 'bg-red-100 text-red-700' : 'bg-blue-100 text-blue-700'
                    }`}>{a.status}</span>
                  </div>
                </div>
              ))}
              {appointments.length === 0 && (
                <div className="text-center py-12 text-gray-400">No appointments scheduled</div>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Prescription Modal */}
      {showPrescModal && (
        <PrescriptionModal
          patient={selectedPatient}
          prediction={prediction}
          onClose={() => setShowPrescModal(false)}
          onSaved={() => {
            setShowPrescModal(false);
            if (selectedPatient) fetchPatientPrescriptions(selectedPatient.id);
          }}
        />
      )}
    </div>
  );
}
