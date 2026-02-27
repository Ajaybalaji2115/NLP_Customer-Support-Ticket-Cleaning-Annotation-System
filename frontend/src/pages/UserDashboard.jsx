import { useState, useEffect } from 'react'
import axios from 'axios'
import Navbar from '../components/Navbar'
import Badge from '../components/Badge'
import { useToast } from '../components/Toast'
import { getSession } from '../auth'

const API = 'http://localhost:5000'
const STORAGE_KEY = 'nlp_tickets'

function loadTickets() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]') }
    catch { return [] }
}

function saveTickets(tickets) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(tickets))
}

export default function UserDashboard() {
    const session = getSession()
    const { showToast, ToastContainer } = useToast()

    const [subject, setSubject] = useState('')
    const [body, setBody] = useState('')
    const [loading, setLoading] = useState(false)
    const [result, setResult] = useState(null)
    const [myTickets, setMyTickets] = useState([])

    useEffect(() => {
        const all = loadTickets()
        setMyTickets(all.filter(t => t.user_email === session?.email))
    }, [])

    async function handleSubmit(e) {
        e.preventDefault()
        if (!body.trim()) return

        setLoading(true)
        setResult(null)

        try {
            const res = await axios.post(`${API}/process`, {
                subject: subject.trim(),
                body: body.trim(),
                user_email: session.email
            })
            const ticket = res.data

            // Save to localStorage
            const all = loadTickets()
            all.unshift(ticket)
            saveTickets(all)
            setMyTickets(prev => [ticket, ...prev])
            setResult(ticket)

            showToast('Ticket submitted and processed successfully!', 'success')
            setSubject('')
            setBody('')
        } catch (err) {
            const msg = err.response?.data?.error || 'Failed to connect to the NLP server. Is Flask running?'
            showToast(msg, 'error')
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="page">
            <Navbar />

            {/* Hero */}
            <div className="dashboard-hero">
                <div className="container">
                    <div className="hero-inner">
                        <div>
                            <h1 className="hero-title">👋 Hello, {session?.name}!</h1>
                            <p className="hero-sub">Submit your support ticket and get instant NLP analysis</p>
                        </div>
                        <div style={{ textAlign: 'right' }}>
                            <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--accent)' }}>{myTickets.length}</div>
                            <div style={{ color: 'var(--muted)', fontSize: '0.82rem' }}>Tickets Submitted</div>
                        </div>
                    </div>
                </div>
            </div>

            <div className="container" style={{ paddingBottom: '48px' }}>

                {/* Feedback Form */}
                <div className="feedback-card">
                    <h2 className="card-title">📝 Submit Feedback / Support Ticket</h2>
                    <form className="feedback-form" onSubmit={handleSubmit}>
                        <div className="form-group">
                            <label className="form-label">Subject</label>
                            <input
                                id="subject-input"
                                className="form-control"
                                type="text"
                                placeholder="e.g. Cannot login to my account"
                                value={subject}
                                onChange={e => setSubject(e.target.value)}
                            />
                        </div>
                        <div className="form-group">
                            <label className="form-label">Message *</label>
                            <textarea
                                id="message-input"
                                className="form-control"
                                placeholder="Describe your issue in detail... (typos are OK — our NLP will clean it!)"
                                value={body}
                                onChange={e => setBody(e.target.value)}
                                rows={5}
                                required
                            />
                        </div>
                        <div>
                            <button
                                id="submit-ticket-btn"
                                className="btn btn-primary"
                                type="submit"
                                disabled={loading || !body.trim()}
                                style={{ minWidth: '180px' }}
                            >
                                {loading ? '⏳ Processing...' : '🚀 Submit Ticket'}
                            </button>
                        </div>
                    </form>

                    {/* NLP Result Panel */}
                    {result && (
                        <div className="result-panel">
                            <h4>✨ NLP Analysis Result — {result.ticket_id}</h4>
                            <div className="result-grid">
                                <div className="result-item">
                                    <div className="result-item-label">Category</div>
                                    <Badge type="category" value={result.category} />
                                </div>
                                <div className="result-item">
                                    <div className="result-item-label">Priority</div>
                                    <Badge type="priority" value={result.priority} />
                                </div>
                                <div className="result-item">
                                    <div className="result-item-label">Sentiment</div>
                                    <Badge type="sentiment" value={result.sentiment} />
                                </div>
                                <div className="result-item">
                                    <div className="result-item-label">Intent</div>
                                    <Badge type="intent" value={result.intent} />
                                </div>
                                <div className="result-item">
                                    <div className="result-item-label">Polarity</div>
                                    <span style={{ fontWeight: 700, color: result.polarity_score < 0 ? 'var(--danger)' : 'var(--success)' }}>
                                        {result.polarity_score}
                                    </span>
                                </div>
                                <div className="result-item">
                                    <div className="result-item-label">Entities Found</div>
                                    <span style={{ fontSize: '0.82rem', color: 'var(--muted)' }}>{result.entities || 'None'}</span>
                                </div>
                            </div>
                            <div className="result-item-label" style={{ marginBottom: '8px' }}>Cleaned Text</div>
                            <div className="cleaned-text-box">{result.cleaned_text}</div>
                        </div>
                    )}
                </div>

                {/* My Submissions Table */}
                <div className="feedback-card">
                    <h2 className="card-title">📋 My Submissions ({myTickets.length})</h2>
                    {myTickets.length === 0 ? (
                        <div className="empty-state">
                            <div className="empty-icon">📭</div>
                            <p>No tickets yet. Submit your first feedback above!</p>
                        </div>
                    ) : (
                        <div className="table-wrap">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Ticket ID</th>
                                        <th>Subject</th>
                                        <th>Category</th>
                                        <th>Priority</th>
                                        <th>Sentiment</th>
                                        <th>Intent</th>
                                        <th>Submitted At</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {myTickets.map(ticket => (
                                        <tr key={ticket.ticket_id}>
                                            <td style={{ fontFamily: 'monospace', color: 'var(--accent)', fontWeight: 600 }}>
                                                {ticket.ticket_id}
                                            </td>
                                            <td style={{ maxWidth: '200px' }}>
                                                <div style={{ fontWeight: 500 }}>{ticket.subject || '(No subject)'}</div>
                                                <div className="text-muted text-sm">{ticket.raw_text?.slice(0, 60)}...</div>
                                            </td>
                                            <td><Badge type="category" value={ticket.category} /></td>
                                            <td><Badge type="priority" value={ticket.priority} /></td>
                                            <td><Badge type="sentiment" value={ticket.sentiment} /></td>
                                            <td><Badge type="intent" value={ticket.intent} /></td>
                                            <td className="text-muted text-sm">{ticket.submitted_at}</td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    )}
                </div>
            </div>

            <ToastContainer />
        </div>
    )
}
