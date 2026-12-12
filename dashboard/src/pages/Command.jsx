import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useApi } from '../hooks'
import { Badge, Card, Empty, Err, usd, when } from '../ui'

export function RunControls({ run, onChange }) {
  const act = (a) => api.post(`/api/runs/${run.id}/${a}`).then(onChange).catch((e) => alert(e.message))
  return (
    <span className="actions">
      {['queued', 'running'].includes(run.status) && <button onClick={() => act('pause')}>Pause</button>}
      {['paused', 'failed'].includes(run.status) && <button onClick={() => act('resume')}>Resume</button>}
      {!['completed', 'cancelled'].includes(run.status) && <button className="danger" onClick={() => act('cancel')}>Cancel</button>}
    </span>
  )
}

export default function Command() {
  const { data, error, reload } = useApi('/api/overview', 4000)
  const topics = useApi('/api/topics')
  const [topic, setTopic] = useState('')
  const [custom, setCustom] = useState('')
  const [estimate, setEstimate] = useState(null)
  const body = custom.trim() ? { topic_title: custom.trim() } : topic ? { topic_slug: topic } : {}
  const start = () => api.post('/api/runs', body).then((r) => { setEstimate(r.estimate); setCustom(''); reload() }).catch((e) => alert(e.message))
  if (!data) return <Err error={error} />
  const c = data.run_counts
  return (
    <>
      <div className="stats">
        <div><b>{c.running + c.queued}</b><span>in progress</span></div>
        <div><b>{c.awaiting_approval}</b><span>awaiting your approval</span></div>
        <div><b>{data.videos}</b><span>videos produced</span></div>
        <div><b>{data.uploaded}</b><span>uploaded</span></div>
        <div><b>{usd(data.costs.month_usd)}</b><span>spent this month</span></div>
      </div>
      <Card title="Start a production run">
        <p className="muted">Runs topic → research → fact-check → script → voice → video → 2 Shorts → thumbnails → metadata → QA → compliance, then waits for your approval before any upload.</p>
        <div className="row">
          <select value={topic} disabled={!!custom.trim()} onChange={(e) => setTopic(e.target.value)}>
            <option value="">Let Topic Discovery choose</option>
            {topics.data?.candidates.filter((t) => t.status !== 'produced').map((t) => <option key={t.slug} value={t.slug}>{t.title}</option>)}
          </select>
          <input placeholder="…or type any topic (researched live)" value={custom} maxLength={150} onChange={(e) => setCustom(e.target.value)} />
          <button className="primary" onClick={start}>Start run</button>
        </div>
        {custom.trim() && !data.llm_active?.web_search && <p className="error small">A new topic needs a provider with web search (Claude Code, Codex, a connected chat or Gemini). See Settings.</p>}
        {data.assistant?.pending_tasks > 0 && <p className="muted">{data.assistant.pending_tasks} step(s) are waiting for your chat assistant to answer through the MCP tools.</p>}
        {estimate && <p className="muted">Estimated cost: {usd(estimate.total_usd)}. {estimate.assumptions.join(' ')}</p>}
      </Card>
      <Card title="Recent runs">
        {data.runs.length === 0 ? <Empty>No runs yet.</Empty> : (
          <table><thead><tr><th>Run</th><th>Status</th><th>Step</th><th>Started</th><th>Cost</th><th></th></tr></thead><tbody>
            {data.runs.map((r) => (
              <tr key={r.id}>
                <td><Link to={`/agents?run=${r.id}`}>{r.id.slice(-8)}</Link></td>
                <td><Badge s={r.status} />{r.error && <div className="error small">{r.error.slice(0, 160)}</div>}</td>
                <td>{r.current_step}</td><td>{when(r.created_at)}</td><td>{usd(r.cost_usd)}</td>
                <td>{r.status === 'awaiting_approval' ? <Link to="/publishing">Review</Link> : <RunControls run={r} onChange={reload} />}</td>
              </tr>))}
          </tbody></table>)}
      </Card>
      <Card title="Providers">
        <table><tbody>
          {Object.entries(data.providers).map(([k, list]) => (
            <tr key={k}><td>{k.toUpperCase()}</td><td>{list.map((p) => <span key={p.name} className={`chip ${p.available ? 'on' : 'off'}`}>{p.name}</span>)}</td></tr>))}
          <tr><td>YOUTUBE</td><td><span className={`chip ${data.youtube_connected ? 'on' : 'off'}`}>{data.youtube_connected ? 'connected' : 'not connected'}</span></td></tr>
          <tr><td>SCHEDULER</td><td><span className={`chip ${data.schedule_enabled ? 'on' : 'off'}`}>{data.schedule_enabled ? 'on' : 'off'}</span></td></tr>
        </tbody></table>
      </Card>
    </>
  )
}
