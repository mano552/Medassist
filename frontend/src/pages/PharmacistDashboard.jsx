import { useState, useEffect } from 'react';
import API from '../api/axios';
import Navbar from '../components/Navbar';
import { Pill, Search, CheckCircle, Clock, ChevronDown, ChevronUp, AlertCircle } from 'lucide-react';

const TABS = ['Pending Prescriptions', 'All Prescriptions', 'Drug Lookup'];

export default function PharmacistDashboard() {
  const [activeTab, setActiveTab] = useState('Pending Prescriptions');
  const [patients, setPatients] = useState([]);
  const [prescriptions, setPrescriptions] = useState([]);
  const [selectedPatient, setSelectedPatient] = useState('');
  const [expanded, setExpanded] = useState(null);
  const [dispensing, setDispensing] = useState(null);
  const [drugQuery, setDrugQuery] = useState('');
  const [drugResult, setDrugResult] = useState(null);
  const [sideEffects, setSideEffects] = useState('');
  const [searchQ, setSearchQ] = useState('');

  const fetchPatients = async () => {
    try { const r = await API.get('/patients/'); setPatients(r.data); } catch (e) { void e; }
  };

  const fetchPrescriptions = async (patientId) => {
    try {
      const r = await API.get(`/prescriptions/patient/${patientId}`);
      setPrescriptions(r.data.prescriptions || []);
    } catch (e) { void e; }
  };

  const dispense = async (id) => {
    setDispensing(id);
    try {
      await API.put(`/prescriptions/${id}/dispense`);
      fetchPrescriptions(selectedPatient);
    } catch (e) { void e; }
    setDispensing(null);
  };

  const lookupDrug = async () => {
    if (!drugQuery.trim()) return;
    try {
      const r = await API.post('/ai/side-effects', { medicine_name: drugQuery });
      setSideEffects(r.data.side_effects);
      setDrugResult(r.data.medicine);
    } catch (e) { void e; }
  };

  useEffect(() => { (async () => { await fetchPatients(); })(); }, []);
  useEffect(() => {
    if (selectedPatient) {
      (async () => { await fetchPrescriptions(selectedPatient); })();
    }
  }, [selectedPatient]);

  const pending = prescriptions.filter(p => p.status === 'active');
  const all = prescriptions;

  const filteredPatients = patients.filter(p =>
    p.full_name?.toLowerCase().includes(searchQ.toLowerCase()) ||
    p.email?.toLowerCase().includes(searchQ.toLowerCase())
  );

  const PrescriptionCard = ({ p }) => (
    <div className="bg-white rounded-2xl shadow overflow-hidden">
      <button className="w-full px-5 py-4 flex items-center justify-between hover:bg-gray-50 transition"
        onClick={() => setExpanded(expanded === p.id ? null : p.id)}>
        <div className="text-left">
          <p className="font-semibold text-gray-800">{p.diagnosis}</p>
          <p className="text-xs text-gray-400">Dr. {p.doctor_name} · Patient ID: {p.patient_id} · {new Date(p.created_at).toLocaleDateString()}</p>
        </div>
        <div className="flex items-center gap-3">
          <span className={`text-xs px-3 py-1 rounded-full font-medium ${
            p.status === 'dispensed' ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'
          }`}>
            {p.status === 'dispensed' ? '✓ Dispensed' : '⏳ Pending'}
          </span>
          {expanded === p.id ? <ChevronUp size={16} className="text-gray-400" /> : <ChevronDown size={16} className="text-gray-400" />}
        </div>
      </button>

      {expanded === p.id && (
        <div className="px-5 pb-5 border-t border-gray-100">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-4">
            {p.medicines.map((m, i) => (
              <div key={i} className="bg-gray-50 rounded-xl p-3">
                <p className="font-semibold text-sm text-gray-800">{m.name}</p>
                <p className="text-xs text-gray-500 mt-0.5">{m.dosage} · {m.frequency} · {m.days} days</p>
                {m.instructions && <p className="text-xs text-teal mt-1 italic">{m.instructions}</p>}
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
          {p.status === 'active' && (
            <button onClick={() => dispense(p.id)} disabled={dispensing === p.id}
              className="mt-4 flex items-center gap-2 bg-green-600 hover:bg-green-700 text-white px-5 py-2.5 rounded-xl text-sm font-medium transition disabled:opacity-60">
              <CheckCircle size={16} />
              {dispensing === p.id ? 'Dispensing...' : 'Mark as Dispensed'}
            </button>
          )}
        </div>
      )}
    </div>
  );

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar title="Pharmacist Dashboard" />

      <div className="bg-white border-b px-6">
        <div className="max-w-6xl mx-auto flex gap-1">
          {TABS.map(t => (
            <button key={t} onClick={() => setActiveTab(t)}
              className={`px-5 py-4 text-sm font-medium border-b-2 whitespace-nowrap transition-colors ${
                activeTab === t ? 'border-turquoise text-turquoise' : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}>{t}</button>
          ))}
        </div>
      </div>

      <div className="max-w-6xl mx-auto p-6">

        {/* Patient selector (shared across prescription tabs) */}
        {(activeTab === 'Pending Prescriptions' || activeTab === 'All Prescriptions') && (
          <div className="bg-white rounded-2xl shadow p-5 mb-5">
            <div className="flex flex-col sm:flex-row gap-4 items-start sm:items-center">
              <div className="flex-1">
                <label className="text-sm font-medium text-gray-700 mb-1 block">Select Patient</label>
                <div className="relative">
                  <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                  <input type="text" placeholder="Search patient..." value={searchQ}
                    onChange={e => setSearchQ(e.target.value)}
                    className="w-full pl-9 pr-4 py-2.5 border-2 border-gray-200 rounded-xl text-sm focus:outline-none focus:border-turquoise" />
                </div>
              </div>
              <div className="flex-1">
                <label className="text-sm font-medium text-gray-700 mb-1 block">Patient List</label>
                <select value={selectedPatient} onChange={e => setSelectedPatient(e.target.value)}
                  className="w-full border-2 border-gray-200 rounded-xl p-2.5 text-sm focus:outline-none focus:border-turquoise">
                  <option value="">-- Select a patient --</option>
                  {filteredPatients.map(p => (
                    <option key={p.id} value={p.id}>{p.full_name} ({p.email})</option>
                  ))}
                </select>
              </div>
            </div>
          </div>
        )}

        {/* ── PENDING ── */}
        {activeTab === 'Pending Prescriptions' && (
          <div className="space-y-4">
            <div className="flex items-center gap-2 mb-2">
              <Clock size={18} className="text-yellow-500" />
              <h2 className="font-bold text-primary">Pending Prescriptions ({pending.length})</h2>
            </div>
            {!selectedPatient ? (
              <div className="bg-white rounded-2xl shadow p-12 text-center text-gray-400">
                <Pill size={48} className="mx-auto mb-3 opacity-30" />
                <p>Select a patient to view their prescriptions</p>
              </div>
            ) : pending.length === 0 ? (
              <div className="bg-white rounded-2xl shadow p-12 text-center text-gray-400">
                <CheckCircle size={48} className="mx-auto mb-3 opacity-30 text-green-400" />
                <p>All prescriptions dispensed for this patient</p>
              </div>
            ) : pending.map(p => <PrescriptionCard key={p.id} p={p} />)}
          </div>
        )}

        {/* ── ALL ── */}
        {activeTab === 'All Prescriptions' && (
          <div className="space-y-4">
            <h2 className="font-bold text-primary flex items-center gap-2">
              <Pill size={18} /> All Prescriptions ({all.length})
            </h2>
            {!selectedPatient ? (
              <div className="bg-white rounded-2xl shadow p-12 text-center text-gray-400">
                <Pill size={48} className="mx-auto mb-3 opacity-30" />
                <p>Select a patient to view their prescriptions</p>
              </div>
            ) : all.length === 0 ? (
              <div className="bg-white rounded-2xl shadow p-12 text-center text-gray-400">No prescriptions found</div>
            ) : all.map(p => <PrescriptionCard key={p.id} p={p} />)}
          </div>
        )}

        {/* ── DRUG LOOKUP ── */}
        {activeTab === 'Drug Lookup' && (
          <div className="max-w-xl space-y-5">
            <h2 className="font-bold text-primary flex items-center gap-2">
              <Pill size={18} /> Drug Side Effects Lookup
            </h2>
            <div className="bg-white rounded-2xl shadow p-6">
              <label className="text-sm font-medium text-gray-700 mb-2 block">Enter Medicine Name</label>
              <div className="flex gap-3">
                <input type="text" placeholder="e.g. doxycycline, metformin..."
                  value={drugQuery} onChange={e => setDrugQuery(e.target.value)}
                  onKeyDown={e => e.key === 'Enter' && lookupDrug()}
                  className="flex-1 border-2 border-gray-200 rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-turquoise" />
                <button onClick={lookupDrug}
                  className="bg-turquoise text-white px-5 py-3 rounded-xl font-medium hover:bg-teal transition text-sm">
                  Lookup
                </button>
              </div>

              {sideEffects && (
                <div className="mt-5">
                  <div className="flex items-center gap-2 mb-3">
                    <AlertCircle size={16} className="text-orange-500" />
                    <h3 className="font-semibold text-gray-800">Side Effects: <span className="text-turquoise capitalize">{drugResult}</span></h3>
                  </div>
                  <div className="bg-orange-50 border border-orange-100 rounded-xl p-4 text-sm text-gray-700 leading-relaxed">
                    {sideEffects}
                  </div>
                </div>
              )}
            </div>

            <div className="bg-blue-50 border border-blue-100 rounded-2xl p-4 text-sm text-blue-700">
              <p className="font-medium mb-1">💡 How to use</p>
              <p>Type any medicine name to look up its known side effects from our database of 2,900+ drugs.</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
