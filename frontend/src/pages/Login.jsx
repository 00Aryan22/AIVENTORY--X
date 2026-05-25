import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../AuthContext';

const DEMO = [
  { label: 'Admin', email: 'admin@aiventory.com', password: 'admin123', role: 'admin' },
  { label: 'Staff', email: 'staff@aiventory.com', password: 'staff123', role: 'staff' },
];

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    await doLogin(email, password);
  }

  async function doLogin(em, pw) {
    setError('');
    setBusy(true);
    try {
      await login(em, pw);
      navigate('/');
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  function quickLogin(demo) {
    setEmail(demo.email);
    setPassword(demo.password);
    doLogin(demo.email, demo.password);
  }

  return (
    <div className="login-page">
      <div className="login-hero">
        <div className="login-hero-inner">
          <div className="brand-mark">A</div>
          <h1>AIventory-X</h1>
          <p>Smart inventory for modern teams. Real-time stock, sales, and purchase orders synced to MySQL.</p>
          <ul className="login-features">
            <li>Admin & Staff roles</li>
            <li>Live dashboard analytics</li>
            <li>GST billing & stock logs</li>
          </ul>
        </div>
      </div>

      <div className="login-panel">
        <div className="login-card">
          <h2>Welcome back</h2>
          <p className="login-sub">Sign in to manage your inventory</p>

          <form onSubmit={handleSubmit}>
            <div className="form-row">
              <label>Email</label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@company.com"
                autoComplete="email"
                required
              />
            </div>
            <div className="form-row">
              <label>Password</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                autoComplete="current-password"
                required
              />
            </div>
            {error && <div className="alert alert-error">{error}</div>}
            <button type="submit" className="btn-primary btn-block" disabled={busy}>
              {busy ? 'Signing in…' : 'Sign in'}
            </button>
          </form>

          <div className="demo-divider"><span>Quick demo login</span></div>
          <div className="demo-buttons">
            {DEMO.map((d) => (
              <button
                key={d.role}
                type="button"
                className={`demo-btn demo-${d.role}`}
                onClick={() => quickLogin(d)}
                disabled={busy}
              >
                <span className="demo-label">{d.label}</span>
                <span className="demo-email">{d.email}</span>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
