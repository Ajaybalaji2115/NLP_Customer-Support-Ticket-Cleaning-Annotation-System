import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { login, register } from '../auth'

export default function LoginPage() {
    const [mode, setMode] = useState('login')   // 'login' | 'register'
    const [name, setName] = useState('')
    const [email, setEmail] = useState('')
    const [password, setPassword] = useState('')
    const [confirm, setConfirm] = useState('')
    const [error, setError] = useState('')
    const [success, setSuccess] = useState('')
    const [loading, setLoading] = useState(false)
    const [showPass, setShowPass] = useState(false)
    const navigate = useNavigate()

    function switchMode(m) {
        setMode(m)
        setError('')
        setSuccess('')
        setName('')
        setEmail('')
        setPassword('')
        setConfirm('')
    }

    async function handleLogin(e) {
        e.preventDefault()
        setError('')
        setLoading(true)
        await new Promise(r => setTimeout(r, 500))

        const session = login(email, password)
        if (!session) {
            setError('Invalid email or password. Please check your credentials or register first.')
            setLoading(false)
            return
        }
        if (session.role === 'admin') navigate('/admin')
        else navigate('/user')
    }

    async function handleRegister(e) {
        e.preventDefault()
        setError('')
        setSuccess('')

        if (password !== confirm) {
            setError('Passwords do not match.')
            return
        }

        setLoading(true)
        await new Promise(r => setTimeout(r, 500))

        const result = register(name, email, password)
        setLoading(false)

        if (!result.success) {
            setError(result.error)
            return
        }

        setSuccess('Account created successfully! You can now log in.')
        setName('')
        setPassword('')
        setConfirm('')
        setTimeout(() => switchMode('login'), 1800)
    }

    return (
        <div className="login-page">
            <div className="glass login-card">
                {/* Logo */}
                <div className="login-logo">🎫</div>
                <h1 className="login-title">NLP Feedback Portal</h1>
                <p className="login-sub">
                    {mode === 'login' ? 'Sign in to submit or review support tickets' : 'Create a new account to get started'}
                </p>

                {/* Tab Switcher */}
                <div style={{
                    display: 'flex',
                    background: 'var(--bg)',
                    borderRadius: '10px',
                    padding: '4px',
                    marginBottom: '28px',
                    border: '1px solid var(--border)'
                }}>
                    <button
                        id="tab-login"
                        type="button"
                        onClick={() => switchMode('login')}
                        style={{
                            flex: 1, padding: '9px', border: 'none', borderRadius: '7px',
                            cursor: 'pointer', fontFamily: 'Inter', fontWeight: 600, fontSize: '0.88rem',
                            transition: 'all 0.2s',
                            background: mode === 'login' ? 'linear-gradient(135deg, var(--accent), var(--accent2))' : 'transparent',
                            color: mode === 'login' ? '#fff' : 'var(--muted)'
                        }}
                    >
                        🔑 Sign In
                    </button>
                    <button
                        id="tab-register"
                        type="button"
                        onClick={() => switchMode('register')}
                        style={{
                            flex: 1, padding: '9px', border: 'none', borderRadius: '7px',
                            cursor: 'pointer', fontFamily: 'Inter', fontWeight: 600, fontSize: '0.88rem',
                            transition: 'all 0.2s',
                            background: mode === 'register' ? 'linear-gradient(135deg, var(--accent), var(--accent2))' : 'transparent',
                            color: mode === 'register' ? '#fff' : 'var(--muted)'
                        }}
                    >
                        📝 Register
                    </button>
                </div>

                {/* Alerts */}
                {error && <div className="error-msg" style={{ marginBottom: '16px' }}>⚠️ {error}</div>}
                {success && (
                    <div style={{
                        background: 'rgba(34,197,94,0.1)', border: '1px solid rgba(34,197,94,0.3)',
                        color: '#86efac', padding: '10px 14px', borderRadius: '8px',
                        fontSize: '0.85rem', marginBottom: '16px'
                    }}>
                        ✅ {success}
                    </div>
                )}

                {/* ── LOGIN FORM ─────────────────────────────── */}
                {mode === 'login' && (
                    <form className="login-form" onSubmit={handleLogin}>
                        <div className="form-group">
                            <label className="form-label">Email Address</label>
                            <input
                                id="login-email"
                                className="form-control"
                                type="email"
                                placeholder="you@example.com"
                                value={email}
                                onChange={e => setEmail(e.target.value)}
                                required
                                autoFocus
                            />
                        </div>
                        <div className="form-group">
                            <label className="form-label">Password</label>
                            <div style={{ position: 'relative' }}>
                                <input
                                    id="login-password"
                                    className="form-control"
                                    type={showPass ? 'text' : 'password'}
                                    placeholder="Your password"
                                    value={password}
                                    onChange={e => setPassword(e.target.value)}
                                    required
                                    style={{ paddingRight: '48px' }}
                                />
                                <button type="button" onClick={() => setShowPass(p => !p)}
                                    style={{ position: 'absolute', right: '14px', top: '50%', transform: 'translateY(-50%)', background: 'none', border: 'none', cursor: 'pointer', color: 'var(--muted)', fontSize: '1rem' }}>
                                    {showPass ? '🙈' : '👁️'}
                                </button>
                            </div>
                        </div>
                        <button id="login-btn" className="btn btn-primary" type="submit" disabled={loading} style={{ width: '100%', padding: '13px' }}>
                            {loading ? '⏳ Signing in...' : '🚀 Sign In'}
                        </button>
                        <p style={{ textAlign: 'center', fontSize: '0.83rem', color: 'var(--muted)', marginTop: '4px' }}>
                            Don't have an account?{' '}
                            <button type="button" onClick={() => switchMode('register')}
                                style={{ background: 'none', border: 'none', color: 'var(--accent)', cursor: 'pointer', fontWeight: 600, fontSize: '0.83rem', padding: 0 }}>
                                Register here
                            </button>
                        </p>
                    </form>
                )}

                {/* ── REGISTER FORM ──────────────────────────── */}
                {mode === 'register' && (
                    <form className="login-form" onSubmit={handleRegister}>
                        <div className="form-group">
                            <label className="form-label">Full Name</label>
                            <input
                                id="reg-name"
                                className="form-control"
                                type="text"
                                placeholder="e.g. John Smith"
                                value={name}
                                onChange={e => setName(e.target.value)}
                                required
                                autoFocus
                            />
                        </div>
                        <div className="form-group">
                            <label className="form-label">Email Address</label>
                            <input
                                id="reg-email"
                                className="form-control"
                                type="email"
                                placeholder="you@example.com"
                                value={email}
                                onChange={e => setEmail(e.target.value)}
                                required
                            />
                        </div>
                        <div className="form-group">
                            <label className="form-label">Password</label>
                            <div style={{ position: 'relative' }}>
                                <input
                                    id="reg-password"
                                    className="form-control"
                                    type={showPass ? 'text' : 'password'}
                                    placeholder="Min 6 characters"
                                    value={password}
                                    onChange={e => setPassword(e.target.value)}
                                    required
                                    style={{ paddingRight: '48px' }}
                                />
                                <button type="button" onClick={() => setShowPass(p => !p)}
                                    style={{ position: 'absolute', right: '14px', top: '50%', transform: 'translateY(-50%)', background: 'none', border: 'none', cursor: 'pointer', color: 'var(--muted)', fontSize: '1rem' }}>
                                    {showPass ? '🙈' : '👁️'}
                                </button>
                            </div>
                        </div>
                        <div className="form-group">
                            <label className="form-label">Confirm Password</label>
                            <input
                                id="reg-confirm"
                                className="form-control"
                                type={showPass ? 'text' : 'password'}
                                placeholder="Re-enter your password"
                                value={confirm}
                                onChange={e => setConfirm(e.target.value)}
                                required
                            />
                        </div>
                        <button id="register-btn" className="btn btn-primary" type="submit" disabled={loading} style={{ width: '100%', padding: '13px' }}>
                            {loading ? '⏳ Creating account...' : '✨ Create Account'}
                        </button>
                        <p style={{ textAlign: 'center', fontSize: '0.83rem', color: 'var(--muted)', marginTop: '4px' }}>
                            Already have an account?{' '}
                            <button type="button" onClick={() => switchMode('login')}
                                style={{ background: 'none', border: 'none', color: 'var(--accent)', cursor: 'pointer', fontWeight: 600, fontSize: '0.83rem', padding: 0 }}>
                                Sign in
                            </button>
                        </p>
                    </form>
                )}

                {/* Help hint */}
                <div className="login-hint" style={{ marginTop: '20px' }}>
                    <strong style={{ color: 'var(--accent)' }}>💡 Info:</strong><br />
                    <strong>Admin:</strong> Use the reserved admin credentials to sign in<br />
                    <strong>Users:</strong> Must <strong>register first</strong> before signing in
                </div>

                <p className="login-footer">Customer Support Ticket Cleaning &amp; Annotation System</p>
            </div>
        </div>
    )
}
