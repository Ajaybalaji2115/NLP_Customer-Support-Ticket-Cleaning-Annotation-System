// Badge component — renders color-coded labels
export default function Badge({ type, value }) {
    const cls = `badge badge-${value?.toLowerCase()}`
    const icons = {
        // Category
        billing: '💳', technical: '⚙️', account: '👤', general: '💬',
        // Priority
        high: '🔴', medium: '🟡', low: '🟢',
        // Sentiment
        positive: '😊', neutral: '😐', negative: '😡',
        // Intent
        complaint: '⚠️', request: '📝', inquiry: '❓', feedback: '💡',
    }
    const icon = icons[value?.toLowerCase()] || ''
    return (
        <span className={cls} title={type}>
            {icon} {value}
        </span>
    )
}
