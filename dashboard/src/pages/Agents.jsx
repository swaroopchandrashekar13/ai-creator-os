import { useSearchParams } from 'react-router-dom'
import { useApi } from '../hooks'
import { Badge, Card, Empty, Err, secs, when } from '../ui'
import { RunControls } from './Command'

function RunDetail({ id }) {
  const { data, error, reload } = useApi(`/api/runs/${id}`, 3000)
  if (!data) return <Err error={error} />
  return (
    <Card title={`Run ${id.slice(-8)}`} right={<span><Badge s={data.status} /> <RunControls run={data} onChange={reload} /></span>}>
      {data.error && <p className="error">{data.error}</p>}
      {data.state?.topic && <p><b>{data.state.topic.title}</b> <span className="muted">score {data.state.topic.score}</span></p>}
      <table><thead><tr><th>Agent</th><th>Status</th><th>Attempt</th><th>Time</th><th>Started</th></tr></thead><tbody>
        {data.agents.map((a) => (
          <tr key={a.id}><td>{a.agent}</td><td><Badge s={a.status} />{a.error && <div className="error small">{a.error.split('\n')[0]}</div>}</td>
            <td>{a.attempt}</td><td>{secs(a.duration_s)}</td><td>{when(a.started_at)}</td></tr>))}
      </tbody></table>
    </Card>
  )
}

export default function Agents() {
  const [q, setQ] = useSearchParams()
  const agents = useApi('/api/agents')
  const runs = useApi('/api/runs', 5000)
  const run = q.get('run') || runs.data?.[0]?.id
  return (
    <>
      <Card title="Runs">
        <select value={run || ''} onChange={(e) => setQ({ run: e.target.value })}>
          {(runs.data || []).map((r) => <option key={r.id} value={r.id}>{r.id.slice(-8)} · {r.status} · {when(r.created_at)}</option>)}
        </select>
      </Card>
      {run ? <RunDetail id={run} /> : <Empty>No runs yet.</Empty>}
      <Card title="Agent registry">
        <Err error={agents.error} />
        <table><thead><tr><th>Agent</th><th>Responsibility</th><th>Permissions</th><th>Retries / timeout</th><th>Status</th></tr></thead><tbody>
          {(agents.data || []).map((a) => (
            <tr key={a.name}><td>{a.name}{a.part_of && <div className="muted small">part of {a.part_of}</div>}</td><td>{a.responsibility}</td>
              <td className="small">{(a.permissions || []).join(', ')}</td><td>{a.max_attempts ? `${a.max_attempts} / ${a.timeout_s}s` : ''}</td><td><Badge s={a.status} /></td></tr>))}
        </tbody></table>
      </Card>
    </>
  )
}
