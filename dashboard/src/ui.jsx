export const Card = ({ title, children, right }) => (
  <section className="card">
    {(title || right) && <header><h3>{title}</h3>{right}</header>}
    {children}
  </section>
)

const TONES = { completed: 'ok', succeeded: 'ok', uploaded: 'ok', passed: 'ok', active: 'ok', running: 'run', queued: 'run',
  awaiting_approval: 'warn', awaiting_script: 'warn', awaiting_gpu: 'warn', paused: 'warn', partial: 'warn', planned: 'muted', failed: 'bad', cancelled: 'muted', candidate: 'muted',
  produced: 'ok', selected: 'run' }
export const Badge = ({ s }) => <span className={`badge ${TONES[s] || 'muted'}`}>{String(s).replaceAll('_', ' ')}</span>

export const Err = ({ error }) => error ? <p className="error">{error.status === 401 ? 'Not signed in: enter your owner token in Settings.' : error.message}</p> : null

export const Empty = ({ children }) => <p className="muted">{children}</p>

export const when = (t) => (t ? new Date(t.endsWith?.('Z') || t.includes?.('+') ? t : t + 'Z').toLocaleString() : '')
export const secs = (s) => (s == null ? '' : s < 60 ? `${s.toFixed(1)} s` : `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, '0')}`)
export const usd = (n) => `$${(n || 0).toFixed(2)}`

export const Phase2 = ({ title, children }) => (
  <Card title={title} right={<Badge s="planned" />}>
    <p>{children}</p>
    <p className="muted">This page is a placeholder until its agents are built. Nothing on it is simulated.</p>
  </Card>
)

export function Checks({ checks }) {
  if (!checks?.length) return <Empty>No checks yet.</Empty>
  return (
    <table className="checks"><tbody>
      {checks.map((c) => (
        <tr key={c.check}><td>{c.passed ? '✓' : c.severity === 'info' ? 'i' : '✗'}</td><td>{c.check.replaceAll('_', ' ')}</td><td className="muted">{String(c.detail)}</td></tr>
      ))}
    </tbody></table>
  )
}
