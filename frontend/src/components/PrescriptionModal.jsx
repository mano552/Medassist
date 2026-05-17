import { useState } from 'react';
import API from '../api/axios';
import { X, Plus, Trash2 } from 'lucide-react';

export default function PrescriptionModal({ patient, prediction, onClose, onSaved }) {
  const [diagnosis, setDiagnosis] = useState(prediction?.predicted_disease || '');
  const [medicines, setMedicines] = useState([
    { name: '', dosage: '', frequency: 'Once daily', days: '7', instructions: '' }
  ]);
  const [instructions, setInstructions] = useState('');
  const [followUp, setFollowUp] = useState('');
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');

  const addMedicine = () => {
    setMedicines([...medicines, { name: '', dosage: '', frequency: 'Once daily', days: '7', instructions: '' }]);
  };

  const removeMedicine = (i) => {
    setMedicines(medicines.filter((_, idx) => idx !== i));
  };

  const updateMedicine = (i, field, value) => {
    const updated = [...medicines];
    updated[i][field] = value;
    setMedicines(updated);
  };

  const handleSave = async () => {
    if (!diagnosis.trim()) { setError('Diagnosis is required'); return; }
    if (!patient) { setError('No patient selected'); return; }
    const validMeds = medicines.filter(m => m.name.trim());
    if (validMeds.length === 0) { setError('Add at least one medicine'); return; }

    setSaving(true);
    setError('');
    try {
      await API.post('/prescriptions/', {
        patient_id: patient.id,
        prediction_id: prediction?.prediction_id || null,
        diagnosis,
        medicines: validMeds,
        instructions,
        follow_up_date: followUp || null
      });
      onSaved();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save prescription');
    }
    setSaving(false);
  };

  const frequencies = ['Once daily', 'Twice daily', 'Three times daily', 'Four times daily',
    'Every 8 hours', 'Every 12 hours', 'As needed', 'Before meals', 'After meals'];

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b sticky top-0 bg-white">
          <div>
            <h2 className="text-xl font-bold text-primary">Write Prescription</h2>
            {patient && <p className="text-sm text-gray-500">Patient: {patient.full_name}</p>}
          </div>
          <button onClick={onClose} className="p-2 hover:bg-gray-100 rounded-xl transition">
            <X size={20} />
          </button>
        </div>

        <div className="p-6 space-y-5">
          {error && (
            <div className="bg-red-50 text-red-700 border border-red-200 px-4 py-3 rounded-xl text-sm">{error}</div>
          )}

          {/* Diagnosis */}
          <div>
            <label className="text-sm font-medium text-gray-700 mb-1 block">Diagnosis *</label>
            <input
              type="text"
              value={diagnosis}
              onChange={(e) => setDiagnosis(e.target.value)}
              placeholder="e.g. Viral Fever, Hypertension"
              className="w-full border-2 border-gray-200 rounded-xl p-3 text-sm focus:outline-none focus:border-turquoise"
            />
          </div>

          {/* Medicines */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="text-sm font-medium text-gray-700">Medicines *</label>
              <button onClick={addMedicine}
                className="flex items-center gap-1 text-turquoise text-xs font-medium hover:text-teal">
                <Plus size={14} /> Add Medicine
              </button>
            </div>

            <div className="space-y-3">
              {medicines.map((med, i) => (
                <div key={i} className="bg-gray-50 rounded-xl p-4 relative">
                  {medicines.length > 1 && (
                    <button onClick={() => removeMedicine(i)}
                      className="absolute top-3 right-3 text-red-400 hover:text-red-600">
                      <Trash2 size={14} />
                    </button>
                  )}
                  <div className="grid grid-cols-2 gap-3">
                    <div className="col-span-2">
                      <input
                        type="text"
                        placeholder="Medicine name *"
                        value={med.name}
                        onChange={(e) => updateMedicine(i, 'name', e.target.value)}
                        className="w-full border border-gray-200 rounded-lg p-2.5 text-sm focus:outline-none focus:border-turquoise bg-white"
                      />
                    </div>
                    <input
                      type="text"
                      placeholder="Dosage (e.g. 500mg)"
                      value={med.dosage}
                      onChange={(e) => updateMedicine(i, 'dosage', e.target.value)}
                      className="border border-gray-200 rounded-lg p-2.5 text-sm focus:outline-none focus:border-turquoise bg-white"
                    />
                    <select
                      value={med.frequency}
                      onChange={(e) => updateMedicine(i, 'frequency', e.target.value)}
                      className="border border-gray-200 rounded-lg p-2.5 text-sm focus:outline-none focus:border-turquoise bg-white">
                      {frequencies.map(f => <option key={f}>{f}</option>)}
                    </select>
                    <input
                      type="number"
                      placeholder="Days"
                      value={med.days}
                      onChange={(e) => updateMedicine(i, 'days', e.target.value)}
                      className="border border-gray-200 rounded-lg p-2.5 text-sm focus:outline-none focus:border-turquoise bg-white"
                    />
                    <input
                      type="text"
                      placeholder="Special instructions"
                      value={med.instructions}
                      onChange={(e) => updateMedicine(i, 'instructions', e.target.value)}
                      className="border border-gray-200 rounded-lg p-2.5 text-sm focus:outline-none focus:border-turquoise bg-white"
                    />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* General instructions */}
          <div>
            <label className="text-sm font-medium text-gray-700 mb-1 block">General Instructions</label>
            <textarea
              value={instructions}
              onChange={(e) => setInstructions(e.target.value)}
              placeholder="Rest, drink plenty of fluids, avoid spicy food..."
              rows={2}
              className="w-full border-2 border-gray-200 rounded-xl p-3 text-sm focus:outline-none focus:border-turquoise resize-none"
            />
          </div>

          {/* Follow-up */}
          <div>
            <label className="text-sm font-medium text-gray-700 mb-1 block">Follow-up Date</label>
            <input
              type="date"
              value={followUp}
              onChange={(e) => setFollowUp(e.target.value)}
              className="border-2 border-gray-200 rounded-xl p-3 text-sm focus:outline-none focus:border-turquoise"
            />
          </div>
        </div>

        {/* Footer */}
        <div className="flex gap-3 p-6 border-t sticky bottom-0 bg-white">
          <button onClick={onClose}
            className="flex-1 border-2 border-gray-200 text-gray-600 py-3 rounded-xl font-medium hover:bg-gray-50 transition">
            Cancel
          </button>
          <button onClick={handleSave} disabled={saving}
            className="flex-1 bg-primary text-white py-3 rounded-xl font-medium hover:bg-teal transition disabled:opacity-60">
            {saving ? 'Saving...' : 'Save Prescription'}
          </button>
        </div>
      </div>
    </div>
  );
}
