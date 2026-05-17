import { useState, useEffect } from 'react';
import { useNavigate, useLocation, Link } from 'react-router-dom';
import API from '../api/axios';
import { Stethoscope, Mail, Lock, Eye, EyeOff } from 'lucide-react';

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPw, setShowPw] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    if (location.state?.registered) {
      setSuccess('Account created! Please sign in.');
    }
  }, [location.state]);

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await API.post('/auth/login', { email, password });
      const { access_token, role, full_name, user_id } = res.data;
      localStorage.setItem('token', access_token);
      localStorage.setItem('role', role);
      localStorage.setItem('full_name', full_name);
      localStorage.setItem('user_id', user_id);

      const routes = { doctor: '/doctor', patient: '/patient', admin: '/admin', pharmacist: '/pharmacist' };
      navigate(routes[role] || '/');
    } catch (err) {
      setError(err.response?.data?.detail || 'Invalid credentials. Please try again.');
    }
    setLoading(false);
  };

  const demoLogin = (demoEmail, demoPassword) => {
    setEmail(demoEmail);
    setPassword(demoPassword);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary via-teal to-turquoise flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-20 h-20 bg-white rounded-full shadow-2xl mb-4">
            <Stethoscope size={40} className="text-primary" />
          </div>
          <h1 className="text-4xl font-bold text-white">MedAssist</h1>
          <p className="text-frost mt-2 text-lg">AI-Powered Hospital Decision Support</p>
        </div>

        {/* Card */}
        <div className="bg-white rounded-3xl shadow-2xl p-8">
          <h2 className="text-2xl font-bold text-primary mb-6 text-center">Sign In</h2>

          {success && (
            <div className="bg-green-50 border border-green-200 text-green-700 px-4 py-3 rounded-xl mb-4 text-sm">
              ✅ {success}
            </div>
          )}
          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-xl mb-4 text-sm">
              {error}
            </div>
          )}

          <form onSubmit={handleLogin} className="space-y-5">
            <div className="relative">
              <Mail size={18} className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400" />
              <input
                type="email"
                placeholder="Email address"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                className="w-full pl-11 pr-4 py-4 border-2 border-gray-200 rounded-2xl focus:outline-none focus:border-turquoise text-gray-700"
              />
            </div>

            <div className="relative">
              <Lock size={18} className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400" />
              <input
                type={showPw ? 'text' : 'password'}
                placeholder="Password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                className="w-full pl-11 pr-12 py-4 border-2 border-gray-200 rounded-2xl focus:outline-none focus:border-turquoise text-gray-700"
              />
              <button type="button" onClick={() => setShowPw(!showPw)}
                className="absolute right-4 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600">
                {showPw ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-primary hover:bg-teal text-white py-4 rounded-2xl font-semibold text-lg transition-all disabled:opacity-60"
            >
              {loading ? 'Signing in...' : 'Sign In'}
            </button>
          </form>

          {/* Demo accounts */}
          <div className="mt-6 pt-6 border-t border-gray-100">
            <p className="text-xs text-gray-500 text-center mb-3 font-medium uppercase tracking-wide">Demo Accounts</p>
            <div className="grid grid-cols-2 gap-2">
              {[
                { label: 'Doctor', email: 'doctor@medassist.com', pw: 'doctor123', color: 'bg-blue-50 text-blue-700 border-blue-200' },
                { label: 'Patient', email: 'patient@medassist.com', pw: 'patient123', color: 'bg-green-50 text-green-700 border-green-200' },
                { label: 'Admin', email: 'admin@medassist.com', pw: 'admin123', color: 'bg-purple-50 text-purple-700 border-purple-200' },
                { label: 'Pharmacist', email: 'pharma@medassist.com', pw: 'pharma123', color: 'bg-orange-50 text-orange-700 border-orange-200' },
              ].map((d) => (
                <button key={d.label} onClick={() => demoLogin(d.email, d.pw)}
                  className={`border rounded-xl py-2 px-3 text-xs font-medium transition-all hover:shadow-sm ${d.color}`}>
                  {d.label}
                </button>
              ))}
            </div>
          </div>
        </div>

        <p className="text-center text-frost text-sm mt-4">
          Don't have an account?{' '}
          <a href="/signup" className="text-white font-semibold underline hover:text-cyan">Sign up</a>
        </p>
        <p className="text-center text-frost text-xs mt-3">
          UET Lahore · Institute of Data Sciences · 2024–2028
        </p>
      </div>
    </div>
  );
}
