// ─────────────────────────────────────────────────────────
// auth.js — Authentication Logic (with Registration)
// ─────────────────────────────────────────────────────────

const ADMIN_EMAIL = 'ajaybalaji197@gmail.com'
const ADMIN_PASSWORD = 'Ajay1234'
const USERS_KEY = 'nlp_registered_users'

/** Load all registered users from localStorage */
function getRegisteredUsers() {
    try { return JSON.parse(localStorage.getItem(USERS_KEY) || '[]') }
    catch { return [] }
}

/** Save registered users list to localStorage */
function saveRegisteredUsers(users) {
    localStorage.setItem(USERS_KEY, JSON.stringify(users))
}

/**
 * Register a new user.
 * Returns: { success: true } or { success: false, error: '...' }
 */
export function register(name, email, password) {
    const trimName = name.trim()
    const trimEmail = email.trim().toLowerCase()
    const trimPass = password.trim()

    // Validation
    if (!trimName || trimName.length < 2)
        return { success: false, error: 'Name must be at least 2 characters.' }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    if (!emailRegex.test(trimEmail))
        return { success: false, error: 'Please enter a valid email address.' }

    if (trimPass.length < 6)
        return { success: false, error: 'Password must be at least 6 characters.' }

    // Admin email cannot be registered as user
    if (trimEmail === ADMIN_EMAIL.toLowerCase())
        return { success: false, error: 'This email is reserved.' }

    // Check for duplicate
    const users = getRegisteredUsers()
    if (users.find(u => u.email === trimEmail))
        return { success: false, error: 'An account with this email already exists. Please log in.' }

    // Save user
    users.push({ name: trimName, email: trimEmail, password: trimPass, registeredAt: new Date().toISOString() })
    saveRegisteredUsers(users)
    return { success: true }
}

/**
 * Login: checks admin credentials or registered user list.
 * Returns session object or null if invalid.
 */
export function login(email, password) {
    const trimEmail = email.trim().toLowerCase()
    const trimPass = password.trim()

    if (!trimEmail || !trimPass) return null

    // ── Admin check ─────────────────────────────────────────
    if (trimEmail === ADMIN_EMAIL.toLowerCase() && trimPass === ADMIN_PASSWORD) {
        const session = { role: 'admin', email: ADMIN_EMAIL, name: 'Ajay' }
        sessionStorage.setItem('nlp_session', JSON.stringify(session))
        return session
    }

    // ── Registered user check ───────────────────────────────
    const users = getRegisteredUsers()
    const user = users.find(u => u.email === trimEmail && u.password === trimPass)
    if (!user) return null

    const session = { role: 'user', email: user.email, name: user.name }
    sessionStorage.setItem('nlp_session', JSON.stringify(session))
    return session
}

/** Get current session */
export function getSession() {
    const raw = sessionStorage.getItem('nlp_session')
    return raw ? JSON.parse(raw) : null
}

/** Logout */
export function logout() {
    sessionStorage.removeItem('nlp_session')
}
