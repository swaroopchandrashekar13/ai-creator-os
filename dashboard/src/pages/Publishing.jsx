import { useState } from 'react'
import { api, media } from '../api'
import { useApi } from '../hooks'
import { Badge, Card, Empty, Err, usd, when } from '../ui'

function AIVideoNote({ runId }) {
  const d = useApi(`/api/runs/${runId}`)
  const ai = d.data?.state?.ai_clips
  if (!ai || !ai.total) return null
  return (
    <p className="muted">
      AI video: {ai.used} of {ai.total} clips came from the video model{ai.usd ? ` (GPU cost ${usd(ai.usd)})` : ''}.
      {ai.fallbacks?.length > 0 && ` ${ai.fallbacks.length} used motion graphics instead (${[...new Set(ai.fallbacks.map((f) => f.reason))].slice(0, 3).join('; ')}).`}
      {' '}Watch the AI scenes closely: models can draw wrong details, hands, text or faces. The upload is marked as altered or synthetic content.
    </p>
  )
}

function Approval({ run, videos, connected, onDone }) {
  const [privacy, setPrivacy] = useState('unlisted')
  const [publishAt, setPublishAt] = useState('')
  const [busy, setBusy] = useState(false)
  const mine = videos.filter((v) => v.run_id === run.id)
  const approve = () => {
    const what = `${mine.length} video(s) as ${privacy}${publishAt ? ` scheduled for ${publishAt}` : ''}`
    if (!confirm(`Upload ${what} to your YouTube channel?`)) return
    setBusy(true)
    api.post(`/api/runs/${run.id}/approve`, { privacy, publish_at: publishAt ? new Date(publishAt).toISOString() : null })
      .then(onDone).catch((e) => alert(e.message)).finally(() => setBusy(false))
  }
  const reject = () => confirm('Reject this run? Nothing will be uploaded.') && api.post(`/api/runs/${run.id}/reject`).then(onDone)
  return (
    <Card title={`Run ${run.id.slice(-8)} is waiting for your approval`} right={<Badge s={run.status} />}>
      <div className="thumbs">
        {mine.map((v) => (
          <div key={v.id}>
            <video controls preload="metadata" poster={media(v.thumbnail_url) || undefined} src={media(v.file_url)}>
              {v.captions_vtt_url && <track kind="captions" srcLang="en" label="English" src={media(v.captions_vtt_url)} />}
            </video>
            <p><b>{v.metadata?.title}</b><br /><span className="muted">{v.kind} · QA {v.qa?.passed ? '✓' : '✗'} · compliance {v.compliance?.passed ? '✓' : '✗'}</span>
              {v.thumbnail_url && <><br /><a href={media(v.thumbnail_url)} target="_blank" rel="noreferrer">Open thumbnail</a></>}</p>
          </div>))}
      </div>
      <AIVideoNote runId={run.id} />
      <p className="muted">The first three videos upload as unlisted for quality checks whatever you choose here (calibration mode). Scheduled uploads are private until their publish time.</p>
      <div className="row">
        <label>Privacy <select value={privacy} onChange={(e) => setPrivacy(e.target.value)}><option>unlisted</option><option>private</option><option>public</option></select></label>
        <label>Publish at (optional) <input type="datetime-local" value={publishAt} onChange={(e) => setPublishAt(e.target.value)} /></label>
        <button className="primary" disabled={!connected || busy} onClick={approve}>{busy ? 'Uploading…' : 'Approve and upload'}</button>
        <button className="danger" onClick={reject}>Reject</button>
      </div>
      {!connected && <p className="error">Connect your YouTube channel in Settings before approving.</p>}
    </Card>
  )
}

export function Publishing() {
  const runs = useApi('/api/runs', 5000)
  const videos = useApi('/api/videos', 10000)
  const pubs = useApi('/api/publications', 10000)
  const yt = useApi('/api/youtube/status')
  const sched = useApi('/api/schedule')
  if (!runs.data || !videos.data) return <Err error={runs.error || videos.error} />
  const waiting = runs.data.filter((r) => r.status === 'awaiting_approval')
  return (
    <>
      {waiting.length ? waiting.map((r) => <Approval key={r.id} run={r} videos={videos.data} connected={yt.data?.connected} onDone={() => { runs.reload(); pubs.reload() }} />)
        : <Card title="Approvals"><Empty>Nothing is waiting for approval.</Empty></Card>}
      <Card title="Uploads">
        {pubs.data?.length ? (
          <table><thead><tr><th>Video</th><th>YouTube</th><th>Privacy</th><th>Publish at</th><th>Status</th><th>Attempts</th></tr></thead><tbody>
            {pubs.data.map((p) => (
              <tr key={p.id}><td>{p.video_id.slice(-8)}</td>
                <td>{p.youtube_video_id ? <a href={`https://www.youtube.com/watch?v=${p.youtube_video_id}`} target="_blank" rel="noreferrer">{p.youtube_video_id}</a> : ''}</td>
                <td>{p.privacy}</td><td>{when(p.publish_at)}</td><td><Badge s={p.status} />{p.error && <div className="error small">{p.error}</div>}</td><td>{p.attempts}</td></tr>))}
          </tbody></table>) : <Empty>No uploads yet.</Empty>}
      </Card>
      <Card title="Publishing calendar" right={<Badge s={sched.data?.enabled ? 'active' : 'paused'} />}>
        <p className="muted">Recurring jobs (UTC cron). Change them in Settings. Daily Shorts publishing from a backlog is planned for a later phase.</p>
        <table><tbody>{sched.data && Object.entries(sched.data.jobs).map(([k, j]) => (
          <tr key={k}><td>{j.description}</td><td><code>{j.cron}</code></td><td><Badge s={j.active ? 'active' : 'planned'} /></td></tr>))}</tbody></table>
      </Card>
    </>
  )
}
