import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useApi } from '../hooks'
import { Badge, Card, Empty, Err, usd, when } from '../ui'

export function RunControls({ run, onChange }) {
  const act = (a) => api.post(`/api/runs/${run.id}/${a}`).then(onChange).catch((e) => alert(e.message))
  return (
    <span className="actions">
      {['queued', 'running', 'awaiting_gpu'].includes(run.status) && <button onClick={() => act('pause')}>Pause</button>}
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
  const [visualsChoice, setVisuals] = useState(null)
  const [profile, setProfile] = useState('')
  const [startFrom, setStartFrom] = useState('')
  const [maxClips, setMaxClips] = useState('')
  const vg = useApi('/api/video-gen')
  const defaultVisuals = vg.data?.default_visuals || 'motion_graphics'  // CREATOR_OS_DEFAULT_VISUALS on the server
  const visuals = visualsChoice || defaultVisuals
  const ai = visuals === 'ai_video'
  const selectedProfile = (vg.data?.profiles || {})[profile || vg.data?.default_profile]
  const body = {
    ...(custom.trim() ? { topic_title: custom.trim() } : topic ? { topic_slug: topic } : {}),
    visuals,
    ...(ai ? { ...(profile ? { video_profile: profile } : {}), ...(startFrom ? { video_start_from: startFrom } : {}),
      ...(maxClips !== '' ? { max_ai_clips: Number(maxClips) } : {}) } : {}),
  }
  const start = () => api.post('/api/runs', body).then((r) => { setEstimate(r.estimate); setCustom(''); reload() }).catch((e) => alert(e.message))
  if (!data) return <Err error={error} />
  const c = data.run_counts
  return (
    <>
      <div className="stats">
        <div><b>{c.running + c.queued + (c.awaiting_gpu || 0)}</b><span>in progress</span></div>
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
        <div className="row">
          <label className="small">Visuals{' '}
            <select value={visuals} onChange={(e) => setVisuals(e.target.value)}>
              <option value="motion_graphics">Motion graphics (free){defaultVisuals === 'motion_graphics' ? ', default' : ''}</option>
              <option value="ai_video">AI video clips on a rented GPU (paid){defaultVisuals === 'ai_video' ? ', default' : ''}</option>
            </select>
          </label>
          {ai && (
            <>
              <label className="small">Quality{' '}
                <select value={profile} onChange={(e) => setProfile(e.target.value)}>
                  <option value="">Default ({vg.data?.default_profile || 'budget'})</option>
                  {Object.entries(vg.data?.profiles || {}).map(([k, p]) => <option key={k} value={k}>{p.label || k} · about {usd(p.est_gpu_s_per_clip * p.usd_per_hour / 3600)} a clip{p.machine === 'pod' ? ' + machine start' : ''}</option>)}
                </select>
              </label>
              <label className="small">AI clips at most{' '}
                <input type="number" min="0" max="500" style={{ width: '6em' }} value={maxClips} onChange={(e) => setMaxClips(e.target.value)}
                  placeholder={String(selectedProfile?.max_clips || vg.data?.limits?.max_ai_clips || 'all')} title="0 = no limit. The rest of the video uses motion graphics." />
              </label>
              <label className="small">Start each clip from{' '}
                <select value={startFrom} onChange={(e) => setStartFrom(e.target.value)}>
                  <option value="">Default ({vg.data?.start_from || 'auto'})</option>
                  <option value="auto">Auto (keyframe for picture scenes, text for the rest)</option>
                  <option value="keyframe">Keyframe image</option>
                  <option value="text">Text prompt only</option>
                </select>
              </label>
            </>
          )}
        </div>
        {ai && vg.data && !vg.data.configured && <p className="error small">No GPU is set up ({vg.data.detail || 'see Settings'}). The run will wait up to the configured time and then use motion graphics.</p>}
        {ai && vg.data?.configured && !vg.data.paid_calls_enabled && vg.data.provider !== 'mock' && <p className="error small">Paid calls are off on the server, so no GPU job will be sent and this run will use motion graphics.</p>}
        {ai && selectedProfile?.machine === 'pod' && <p className="muted small">This profile rents an hourly GPU for the run and deletes it as soon as the clips are done, so nothing keeps billing between runs. Key scenes get AI footage first (picture scenes, then Shorts, then data scenes).</p>}
        {ai && <p className="muted small">Each clip that fails, times out or would pass the spending cap uses motion graphics instead. Nothing is uploaded without your approval.</p>}
        {custom.trim() && !data.llm_active?.web_search && <p className="error small">A new topic needs a provider with web search (Claude Code, Codex, a connected chat or Gemini). See Settings.</p>}
        {data.assistant?.pending_tasks > 0 && <p className="muted">{data.assistant.pending_tasks} step(s) are waiting for your chat assistant to answer through the MCP tools.</p>}
        {estimate && <p className="muted">Estimated cost: {usd(estimate.total_usd)}. {estimate.assumptions.join(' ')}</p>}
        {estimate?.ai_video && <p className="muted">AI video estimate: about {estimate.ai_video.clips} clips, {estimate.ai_video.gpu_hours} GPU hours, {usd(estimate.ai_video.gpu_usd)} (capped at {usd(estimate.ai_video.capped_at_usd)}), roughly {estimate.ai_video.wall_clock_minutes} minutes. {estimate.ai_video.assumptions.join(' ')}</p>}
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
