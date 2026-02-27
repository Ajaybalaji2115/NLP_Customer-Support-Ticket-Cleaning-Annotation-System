import { useEffect, useState } from 'react'

export default function Toast({ message, type = 'success', onDone }) {
    useEffect(() => {
        const t = setTimeout(onDone, 3500)
        return () => clearTimeout(t)
    }, [])

    return (
        <div className={`toast toast-${type}`}>
            {type === 'success' ? '✅' : '❌'} {message}
        </div>
    )
}

export function useToast() {
    const [toasts, setToasts] = useState([])

    function showToast(message, type = 'success') {
        const id = Date.now()
        setToasts(p => [...p, { id, message, type }])
    }

    function removeToast(id) {
        setToasts(p => p.filter(t => t.id !== id))
    }

    function ToastContainer() {
        return (
            <div className="toast-wrap">
                {toasts.map(t => (
                    <Toast key={t.id} message={t.message} type={t.type} onDone={() => removeToast(t.id)} />
                ))}
            </div>
        )
    }

    return { showToast, ToastContainer }
}
