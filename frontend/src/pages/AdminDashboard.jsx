import { useState, useEffect } from 'react'
import Navbar from '../components/Navbar'
import Badge from '../components/Badge'
import { getSession } from '../auth'

const STORAGE_KEY = 'nlp_tickets'

function loadAllTickets() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]') }
    catch { return [] }
}

export default function AdminDashboard() {
    const session = getSession()
    const [tickets, setTickets] = useState([])
    const [search, setSearch] = useState('')
    const [catFilter, setCatFilter] = useState('all')
    const [priFilter, setPriFilter] = useState('all')
    const [senFilter, setSenFilter] = useState('all')
    const [expanded, setExpanded] = useState(null)

    useEffect(() => {
        setTickets(loadAllTickets())
        // Poll for new tickets every 5s (user might submit in another tab)
        const interval = setInterval(() => setTickets(loadAllTickets()), 5000)
        return () => clearInterval(interval)
    }, [])

    // Derived stats
    const total = tickets.length
    const highPri = tickets.filter(t => t.priority === 'high').length
    const negSent = tickets.filter(t => t.sentiment === 'negative').length
    const billing = tickets.filter(t => t.category === 'billing').length
    const technical = tickets.filter(t => t.category === 'technical').length

    // Filtered list
    const filtered = tickets.filter(t => {
        const matchSearch = !search ||
            t.raw_text?.toLowerCase().includes(search.toLowerCase()) ||
            t.subject?.toLowerCase().includes(search.toLowerCase()) ||
            t.user_email?.toLowerCase().includes(search.toLowerCase()) ||
            t.ticket_id?.toLowerCase().includes(search.toLowerCase())
        const matchCat = catFilter === 'all' || t.category === catFilter
        const matchPri = priFilter === 'all' || t.priority === priFilter
        const matchSen = senFilter === 'all' || t.sentiment === senFilter
        return matchSearch && matchCat && matchPri && matchSen
    })

    function toggleExpanded(id) {
        setExpanded(prev => prev === id ? null : id)
    }

    return (
        <div className="page">
            <Navbar />

            {/* Hero */}
            <div className="dashboard-hero">
                <div className="container">
                    <div className="hero-inner">
                        <div>
                            <h1 className="hero-title">🛡️ Admin Dashboard</h1>
                            <p className="hero-sub">NLP-processed customer support tickets — all submissions</p>
                        </div>
                        <div style={{ color: 'var(--muted)', fontSize: '0.82rem', textAlign: 'right' }}>
                            Logged in as<br />
                            <span style={{ color: 'var(--accent)', fontWeight: 600 }}>{session?.email}</span>
                        </div>
                    </div>
                </div>
            </div>

            <div className="container" style={{ paddingBottom: '48px' }}>

                {/* Stats Bar */}
                <div className="stats-grid">
                    <div className="stat-card">
                        <div className="stat-value" style={{ color: 'var(--accent)' }}>{total}</div>
                        <div className="stat-label">Total Tickets</div>
                    </div>
                    <div className="stat-card">
                        <div className="stat-value" style={{ color: 'var(--danger)' }}>{highPri}</div>
                        <div className="stat-label">High Priority</div>
                    </div>
                    <div className="stat-card">
                        <div className="stat-value" style={{ color: 'var(--danger)' }}>{negSent}</div>
                        <div className="stat-label">Negative Sentiment</div>
                    </div>
                    <div className="stat-card">
                        <div className="stat-value" style={{ color: 'var(--cat-billing)' }}>{billing}</div>
                        <div className="stat-label">Billing Issues</div>
                    </div>
                    <div className="stat-card">
                        <div className="stat-value" style={{ color: 'var(--cat-technical)' }}>{technical}</div>
                        <div className="stat-label">Technical Issues</div>
                    </div>
                </div>

                {/* All Tickets Panel */}
                <div className="feedback-card">
                    <h2 className="card-title">
                        📊 All Submissions
                        <span style={{ marginLeft: 'auto', fontSize: '0.82rem', color: 'var(--muted)', fontWeight: 400 }}>
                            {filtered.length} of {total} tickets
                        </span>
                    </h2>

                    {/* Filters */}
                    <div className="filter-bar">
                        <input
                            id="search-input"
                            className="search-input"
                            placeholder="🔍 Search by user, subject, or ticket ID..."
                            value={search}
                            onChange={e => setSearch(e.target.value)}
                        />
                        <select id="cat-filter" className="filter-select" value={catFilter} onChange={e => setCatFilter(e.target.value)}>
                            <option value="all">All Categories</option>
                            <option value="billing">💳 Billing</option>
                            <option value="technical">⚙️ Technical</option>
                            <option value="account">👤 Account</option>
                            <option value="general">💬 General</option>
                        </select>
                        <select id="pri-filter" className="filter-select" value={priFilter} onChange={e => setPriFilter(e.target.value)}>
                            <option value="all">All Priorities</option>
                            <option value="high">🔴 High</option>
                            <option value="medium">🟡 Medium</option>
                            <option value="low">🟢 Low</option>
                        </select>
                        <select id="sen-filter" className="filter-select" value={senFilter} onChange={e => setSenFilter(e.target.value)}>
                            <option value="all">All Sentiments</option>
                            <option value="positive">😊 Positive</option>
                            <option value="neutral">😐 Neutral</option>
                            <option value="negative">😡 Negative</option>
                        </select>
                    </div>

                    {filtered.length === 0 ? (
                        <div className="empty-state">
                            <div className="empty-icon">{total === 0 ? '📭' : '🔍'}</div>
                            <p>{total === 0 ? 'No tickets submitted yet. Users will appear here once they submit feedback.' : 'No tickets match your filters.'}</p>
                        </div>
                    ) : (
                        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                            {filtered.map(ticket => (
                                <div
                                    key={ticket.ticket_id}
                                    style={{
                                        background: 'var(--bg)',
                                        border: '1px solid var(--border)',
                                        borderRadius: '12px',
                                        overflow: 'hidden',
                                        transition: 'border-color 0.2s',
                                        borderColor: expanded === ticket.ticket_id ? 'var(--accent)' : 'var(--border)'
                                    }}
                                >
                                    {/* Ticket Header — always visible */}
                                    <div
                                        onClick={() => toggleExpanded(ticket.ticket_id)}
                                        style={{
                                            padding: '16px 20px',
                                            cursor: 'pointer',
                                            display: 'flex',
                                            alignItems: 'center',
                                            gap: '14px',
                                            flexWrap: 'wrap'
                                        }}
                                    >
                                        <span style={{ fontFamily: 'monospace', color: 'var(--accent)', fontWeight: 700, fontSize: '0.85rem', minWidth: '100px' }}>
                                            {ticket.ticket_id}
                                        </span>
                                        <div style={{ flex: 1, minWidth: '160px' }}>
                                            <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>{ticket.subject || '(No subject)'}</div>
                                            <div style={{ color: 'var(--muted)', fontSize: '0.78rem', marginTop: '2px' }}>
                                                👤 {ticket.user_email} &nbsp;·&nbsp; 🕐 {ticket.submitted_at}
                                            </div>
                                        </div>
                                        <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
                                            <Badge type="category" value={ticket.category} />
                                            <Badge type="priority" value={ticket.priority} />
                                            <Badge type="sentiment" value={ticket.sentiment} />
                                            <Badge type="intent" value={ticket.intent} />
                                        </div>
                                        <span style={{ color: 'var(--muted)', fontSize: '1rem', marginLeft: '4px' }}>
                                            {expanded === ticket.ticket_id ? '🔼' : '🔽'}
                                        </span>
                                    </div>

                                    {/* Expanded Detail */}
                                    {expanded === ticket.ticket_id && (
                                        <div style={{ borderTop: '1px solid var(--border)', padding: '20px', background: 'rgba(79,142,247,0.03)' }}>
                                            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', marginBottom: '16px' }}>
                                                <div>
                                                    <div className="form-label" style={{ marginBottom: '8px' }}>🗒️ Original Message</div>
                                                    <div style={{ background: 'var(--bg)', borderRadius: '8px', padding: '12px', fontSize: '0.84rem', color: '#fca5a5', lineHeight: '1.6', border: '1px solid var(--border)' }}>
                                                        {ticket.raw_text}
                                                    </div>
                                                </div>
                                                <div>
                                                    <div className="form-label" style={{ marginBottom: '8px' }}>✨ Cleaned Text (NLP)</div>
                                                    <div className="cleaned-text-box" style={{ height: '100%' }}>
                                                        {ticket.cleaned_text}
                                                    </div>
                                                </div>
                                            </div>
                                            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '12px' }}>
                                                <div className="result-item" style={{ background: 'var(--card)', borderRadius: '8px', padding: '10px 14px' }}>
                                                    <div className="result-item-label">🏷️ Entities (NER)</div>
                                                    <div style={{ fontSize: '0.82rem', color: 'var(--muted)', marginTop: '4px' }}>{ticket.entities || 'None found'}</div>
                                                </div>
                                                <div className="result-item" style={{ background: 'var(--card)', borderRadius: '8px', padding: '10px 14px' }}>
                                                    <div className="result-item-label">🔤 Key Tokens</div>
                                                    <div style={{ fontSize: '0.78rem', color: 'var(--muted)', marginTop: '4px', wordBreak: 'break-word' }}>{ticket.tokens?.slice(0, 80) || 'N/A'}</div>
                                                </div>
                                                <div className="result-item" style={{ background: 'var(--card)', borderRadius: '8px', padding: '10px 14px' }}>
                                                    <div className="result-item-label">🌱 Lemmas</div>
                                                    <div style={{ fontSize: '0.78rem', color: 'var(--muted)', marginTop: '4px', wordBreak: 'break-word' }}>{ticket.lemmas?.slice(0, 80) || 'N/A'}</div>
                                                </div>
                                                <div className="result-item" style={{ background: 'var(--card)', borderRadius: '8px', padding: '10px 14px' }}>
                                                    <div className="result-item-label">📊 Polarity Score</div>
                                                    <div style={{
                                                        fontSize: '1.4rem', fontWeight: 800, marginTop: '4px',
                                                        color: ticket.polarity_score < -0.1 ? 'var(--danger)' :
                                                            ticket.polarity_score > 0.1 ? 'var(--success)' : 'var(--muted)'
                                                    }}>{ticket.polarity_score}</div>
                                                </div>
                                            </div>
                                        </div>
                                    )}
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            </div>
        </div>
    )
}
