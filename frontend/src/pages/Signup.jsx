import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import API from '../api/axios';
import { Stethoscope, User, Mail, Lock, Phone, Eye, EyeOff, ChevronRight } from 'lucide-react';

const ROLES = [
  { value: 'patient',     label: 'Patient',     desc: 'Register as a patient',          color: 'border-green-400 bg-green-50',   active: 'border-green-500 bg-green-100 ring-2 ring-green-300' },
  { value: 'doctor',      label: 'Doctor',      desc: 'Register as a doctor',           color: 'border-blue-400 bg-blue-50',     active: 'border-blue-500 bg-blue-100 ring-2 ring-blue-300' },
  { value: 'pharmacist',  label: 'Pharmacist',  desc: 'Register as a pharmacist',       color: 'border-orange-400 bg-orange-50', active: 'border-orange-500 bg-orange-100 ring-2 ring-orange-300' },
];

export default function Signup() {
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [role, setRole] = useState('patient');
  const [form, setForm] = useState({ full_name: '', email: '', password: '', confirm: '', phone: '', specialization: '', department: '' });
  const [showPw, setShowPw] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const validateStep1 = () => {
    // No validation needed for role selection
    return null;
  };

  const validateStep2 = () => {
    if (form.password.length < 6) return 'Password must be at least 6 characters';
    if (form.password !== form.confirm) return 'Passwords do not match';
    return null;
  };

  const handleNext = () => {
    setError('');
    const err = step === 1 ? validateStep1() : null;
    if (err) { setError(err); return; }
    setStep(s => s + 1);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    const err = validateStep2();
    if (err) { setError(err); return; }

    setLoading(true);
    try {
      const payload = {
        full_name: form.full_name,
        email: form.email,
        password: form.password,
        role,
        phone: form.phone || null,
        specialization: form.specialization || null,
        department: form.department || null,
      };
      await API.post('/auth/register', payload);
      navigate('/', { state: { registered: true } });
    } catch (err) {
      setError(err.response?.data?.detail || 'Registration failed. Please try again.');
    }
    setLoading(false);
  };

  const departments = ['General Medicine', 'Cardiology', 'Neurology', 'Pulmonology',
    'Gastroenterology', 'Endocrinology', 'Dermatology', 'Orthopedics',
    'Urology', 'Hematology', 'Psychiatry', 'ENT', 'Ophthalmology', 'Oncology'];

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary via-teal to-turquoise flex items-center justify-center p-4">
      <div className="w-full max-w-lg">
        {/* Logo */}
        <div className="text-center mb-6">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-white rounded-full shadow-xl mb-3">
            <Stethoscope size={32} className="text-primary" />
          </div>
          <h1 className="text-3xl font-bold text-white">MedAssist</h1>
          <p className="text-frost text-sm mt-1">Create your account</p>
        </div>

        {/* Progress */}
        <div className="flex items-center justify-center gap-2 mb-6">
          {[1, 2, 3].map(s => (
            <div key={s} className="flex items-center gap-2">
              <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold transition-all ${
                step >= s ? 'bg-white text-primary' : 'bg-white/20 text-white'
              }`}>{s}</div>
              {s < 3 && <div className={`w-12 h-1 rounded ${step > s ? 'bg-white' : 'bg-white/20'}`} />}
            </div>
          ))}
        </div>
        <div className="flex justify-between text-xs text-frost mb-6 px-2">
          <span>Role</span><span>Details</span><span>Password</span>
        </div>

        <div className="bg-white rounded-3xl shadow-2xl p-8">
          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-xl mb-5 text-sm">
              {error}
            </div>
          )}

          {/* STEP 1 — Role Selection */}
          {step === 1 && (
            <div>
              <h2 className="text-xl font-bold text-primary mb-5">Choose your role</h2>
              <div className="space-y-3 mb-6">
                {ROLES.map(r => (
                  <button key={r.value} type="button" onClick={() => setRole(r.value)}
                    className={`w-full text-left p-4 rounded-2xl border-2 transition-all ${role === r.value ? r.active : r.color}`}>
                    <div className="font-semibold text-gray-800">{r.label}</div>
                    <div className="text-xs text-gray-500 mt-0.5">{r.desc}</div>
                  </button>
                ))}
              </div>
              <button onClick={handleNext}
                className="w-full bg-primary text-white py-4 rounded-2xl font-semibold flex items-center justify-center gap-2 hover:bg-teal transition">
                Continue <ChevronRight size={18} />
              </button>
            </div>
          )}

          {/* STEP 2 — Personal Details */}
          {step === 2 && (
            <div>
              <h2 className="text-xl font-bold text-primary mb-5">Personal details</h2>
              <div className="space-y-4">
                <div className="relative">
                  <User size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                  <input type="text" placeholder="Full name *" value={form.full_name}
                    onChange={e => set('full_name', e.target.value)}
                    className="w-full pl-10 pr-4 py-3 border-2 border-gray-200 rounded-xl text-sm focus:outline-none focus:border-turquoise" />
                </div>
                <div className="relative">
                  <Mail size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                  <input type="email" placeholder="Email address *" value={form.email}
                    onChange={e => set('email', e.target.value)}
                    className="w-full pl-10 pr-4 py-3 border-2 border-gray-200 rounded-xl text-sm focus:outline-none focus:border-turquoise" />
                </div>
                <div className="relative">
                  <Phone size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                  <input type="tel" placeholder="Phone number" value={form.phone}
                    onChange={e => set('phone', e.target.value)}
                    className="w-full pl-10 pr-4 py-3 border-2 border-gray-200 rounded-xl text-sm focus:outline-none focus:border-turquoise" />
                </div>
                {role === 'doctor' && (
                  <>
                    <input type="text" placeholder="Specialization (e.g. Cardiology)" value={form.specialization}
                      onChange={e => set('specialization', e.target.value)}
                      className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl text-sm focus:outline-none focus:border-turquoise" />
                    <select value={form.department} onChange={e => set('department', e.target.value)}
                      className="w-full px-4 py-3 border-2 border-gray-200 rounded-xl text-sm focus:outline-none focus:border-turquoise text-gray-600">
                      <option value="">Select Department</option>
                      {departments.map(d => <option key={d}>{d}</option>)}
                    </select>
                  </>
                )}
              </div>
              <div className="flex gap-3 mt-6">
                <button onClick={() => setStep(1)}
                  className="flex-1 border-2 border-gray-200 text-gray-600 py-3 rounded-xl font-medium hover:bg-gray-50 transition">
                  Back
                </button>
                <button onClick={handleNext}
                  className="flex-1 bg-primary text-white py-3 rounded-xl font-semibold flex items-center justify-center gap-2 hover:bg-teal transition">
                  Continue <ChevronRight size={18} />
                </button>
              </div>
            </div>
          )}

          {/* STEP 3 — Password */}
          {step === 3 && (
            <form onSubmit={handleSubmit}>
              <h2 className="text-xl font-bold text-primary mb-5">Set your password</h2>
              <div className="space-y-4">
                <div className="relative">
                  <Lock size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                  <input type={showPw ? 'text' : 'password'} placeholder="Password (min 6 chars) *"
                    value={form.password} onChange={e => set('password', e.target.value)}
                    className="w-full pl-10 pr-12 py-3 border-2 border-gray-200 rounded-xl text-sm focus:outline-none focus:border-turquoise" />
                  <button type="button" onClick={() => setShowPw(!showPw)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400">
                    {showPw ? <EyeOff size={16} /> : <Eye size={16} />}
                  </button>
                </div>
                <div className="relative">
                  <Lock size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
                  <input type="password" placeholder="Confirm password *"
                    value={form.confirm} onChange={e => set('confirm', e.target.value)}
                    className="w-full pl-10 pr-4 py-3 border-2 border-gray-200 rounded-xl text-sm focus:outline-none focus:border-turquoise" />
                </div>

                {/* Password strength */}
                {form.password && (
                  <div className="space-y-1">
                    {[
                      { label: 'At least 6 characters', ok: form.password.length >= 6 },
                      { label: 'Contains a number', ok: /\d/.test(form.password) },
                      { label: 'Passwords match', ok: form.password === form.confirm && form.confirm.length > 0 },
                    ].map(r => (
                      <div key={r.label} className={`flex items-center gap-2 text-xs ${r.ok ? 'text-green-600' : 'text-gray-400'}`}>
                        <span>{r.ok ? '✓' : '○'}</span> {r.label}
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="flex gap-3 mt-6">
                <button type="button" onClick={() => setStep(2)}
                  className="flex-1 border-2 border-gray-200 text-gray-600 py-3 rounded-xl font-medium hover:bg-gray-50 transition">
                  Back
                </button>
                <button type="submit" disabled={loading}
                  className="flex-1 bg-primary text-white py-3 rounded-xl font-semibold hover:bg-teal transition disabled:opacity-60">
                  {loading ? 'Creating account...' : 'Create Account'}
                </button>
              </div>
            </form>
          )}

          <p className="text-center text-sm text-gray-500 mt-6">
            Already have an account?{' '}
            <Link to="/" className="text-turquoise font-medium hover:text-teal">Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  );
}
