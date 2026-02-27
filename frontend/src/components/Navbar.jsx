import { useNavigate } from 'react-router-dom'
import { logout, getSession } from '../auth'

export default function Navbar() {
    const navigate = useNavigate()
    const session = getSession()

    function handleLogout() {
        logout()
        navigate('/login')
    }

    return (
        <nav className="navbar">
            <a className="navbar-brand" href="#">
                <div className="logo-icon">🎫</div>
                <span>NLP Feedback Portal</span>
            </a>
            <div className="navbar-right">
                {session && (
                    <div className="user-pill">
                        {session.role === 'admin' ? '🛡️ Admin' : '👤 User'}&nbsp;&nbsp;
                        <span>{session.name || session.email}</span>
                    </div>
                )}
                <button id="logout-btn" className="btn btn-danger" onClick={handleLogout}>
                    🚪 Logout
                </button>
            </div>
        </nav>
    )
}
