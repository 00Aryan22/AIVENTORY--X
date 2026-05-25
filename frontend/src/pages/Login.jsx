import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../AuthContext';
import { api } from '../api';

const DEMO = [
  { label: 'Admin', email: 'admin@aiventory.com', password: 'admin123', role: 'admin' },
  { label: 'Staff', email: 'staff@aiventory.com', password: 'staff123', role: 'staff' },
];

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [isSignUp, setIsSignUp] = useState(false);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('staff');
  const [error, setError] = useState('');
  const [successMsg, setSuccessMsg] = useState('');
  const [busy, setBusy] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setSuccessMsg('');
    setBusy(true);
    try {
      if (isSignUp) {
        // 1. Submit signup request to backend
        await api('/auth/signup', {
          method: 'POST',
          body: JSON.stringify({ name, email, password, role }),
        });
        setSuccessMsg('Account created successfully! Logging you in...');
        // 2. Wait slightly for the success toast message to register
        await new Promise((resolve) => setTimeout(resolve, 800));
      }
      // 3. Authenticate user session
      await login(email, password);
      navigate('/');
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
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
          <h2>{isSignUp ? 'Create account' : 'Welcome back'}</h2>
          <p className="login-sub">
            {isSignUp ? 'Register to manage your local inventory' : 'Sign in to manage your inventory'}
          </p>

          <form onSubmit={handleSubmit}>
            {isSignUp && (
              <div className="form-row">
                <label>Full Name</label>
                <input
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="John Doe"
                  required
                />
              </div>
            )}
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
                autoComplete={isSignUp ? 'new-password' : 'current-password'}
                required
              />
            </div>
            {isSignUp && (
              <div className="form-row">
                <label>Role</label>
                <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.25rem' }}>
                  <button
                    type="button"
                    className="btn-secondary btn-sm"
                    style={{
                      flex: 1,
                      backgroundColor: role === 'staff' ? 'var(--accent-light)' : 'var(--surface-2)',
                      color: role === 'staff' ? 'var(--staff)' : 'var(--text-muted)',
                      border: role === 'staff' ? '1px solid var(--staff)' : '1px solid transparent',
                    }}
                    onClick={() => setRole('staff')}
                  >
                    Staff Member
                  </button>
                  <button
                    type="button"
                    className="btn-secondary btn-sm"
                    style={{
                      flex: 1,
                      backgroundColor: role === 'admin' ? '#ede9fe' : 'var(--surface-2)',
                      color: role === 'admin' ? 'var(--admin)' : 'var(--text-muted)',
                      border: role === 'admin' ? '1px solid var(--admin)' : '1px solid transparent',
                    }}
                    onClick={() => setRole('admin')}
                  >
                    Admin Manager
                  </button>
                </div>
              </div>
            )}
            {error && <div className="alert alert-error">{error}</div>}
            {successMsg && (
              <div
                className="alert"
                style={{
                  background: 'var(--success-bg)',
                  color: 'var(--success)',
                  border: '1px solid #bbf7d0',
                }}
              >
                {successMsg}
              </div>
            )}
            <button type="submit" className="btn-primary btn-block" disabled={busy}>
              {busy ? (isSignUp ? 'Creating account…' : 'Signing in…') : (isSignUp ? 'Sign Up' : 'Sign In')}
            </button>
          </form>

          <div style={{ marginTop: '1.25rem', textAlign: 'center', fontSize: '0.85rem' }}>
            <span style={{ color: 'var(--text-muted)' }}>
              {isSignUp ? 'Already have an account? ' : 'New here? '}
            </span>
            <button
              type="button"
              className="btn-ghost"
              style={{
                display: 'inline',
                padding: '0',
                border: 'none',
                background: 'none',
                color: 'var(--accent)',
                cursor: 'pointer',
                fontWeight: '700',
              }}
              onClick={() => {
                setIsSignUp(!isSignUp);
                setError('');
                setSuccessMsg('');
              }}
            >
              {isSignUp ? 'Sign In' : 'Create an account'}
            </button>
          </div>

          {!isSignUp && (
            <>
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
            </>
          )}
        </div>
      </div>
    </div>
  );
}
