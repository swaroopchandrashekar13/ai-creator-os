import { useState } from 'react'
import { media } from '../api'
import { useApi } from '../hooks'
import { Badge, Card, Checks, Empty, Err, secs, when } from '../ui'

function VideoCard({ v, vertical }) {
  const [tab, setTab] = useState('meta')
  return (
    <Card title={v.metadata?.title || v.id} right={<Badge s={v.status} />}>
      <div className={vertical ? 'media vertical' : 'media'}>
        <video controls preload="metadata" poster={media(v.thumbnail_url)} src={media(v.file_url)}>
          {v.captions_vtt_url && <track kind="captions" srcLang="en" label="English" src={media(v.captions_vtt_url)} />}
        </video>
        <div>
          <p className="muted">{secs(v.duration_s)} · {when(v.created_at)} · QA <Badge s={v.qa?.passed ? 'passed' : 'failed'} /> · Compliance <Badge s={v.compliance?.passed ? 'passed' : 'failed'} /></p>
          <div className="tabs">{['meta', 'qa', 'compliance'].map((t) => <button key={t} className={tab === t ? 'on' : ''} onClick={() => setTab(t)}>{t}</button>)}</div>
          {tab === 'meta' && <pre className="desc">{v.metadata?.description}{'\n\nTags: '}{(v.metadata?.tags || []).join(', ')}</pre>}
          {tab === 'qa' && <Checks checks={v.qa?.checks} />}
          {tab === 'compliance' && <Checks checks={v.compliance?.checks} />}
          {v.thumbnail_url && <a href={media(v.thumbnail_url)} target="_blank" rel="noreferrer">Open thumbnail</a>}
        </div>
      </div>
    </Card>
  )
}

export function VideoProduction() {
  const { data, error } = useApi('/api/videos', 10000)
  if (!data) return <Err error={error} />
  const long = data.filter((v) => v.kind === 'long')
  return long.length ? long.map((v) => <VideoCard key={v.id} v={v} />) : <Empty>No videos yet. Start a run from the Command Center.</Empty>
}

export function ShortsStudio() {
  const { data, error } = useApi('/api/videos', 10000)
  if (!data) return <Err error={error} />
  const shorts = data.filter((v) => v.kind === 'short')
  return <div className="grid">{shorts.length ? shorts.map((v) => <VideoCard key={v.id} v={v} vertical />) : <Empty>No Shorts yet.</Empty>}</div>
}

export function ScriptStudio() {
  const runs = useApi('/api/runs')
  const [run, setRun] = useState('')
  const script = useApi(run ? `/api/runs/${run}/script` : null)
  const done = (runs.data || []).filter((r) => r.current_step && !['discover_topic', 'research', 'fact_check'].includes(r.current_step))
  const s = script.data
  return (
    <>
      <Card title="Script">
        <select value={run} onChange={(e) => setRun(e.target.value)}>
          <option value="">Choose a run…</option>
          {done.map((r) => <option key={r.id} value={r.id}>{r.id.slice(-8)} · {r.status}</option>)}
        </select>
        <Err error={script.error} />
      </Card>
      {s && (
        <>
          <Card title={s.working_title || 'Script'}>
            <p className="muted">{s.provider} · {s.sections?.length} sections</p>
            {s.sections?.map((sec) => (
              <div key={sec.id} className="section"><h4>{sec.title}</h4>
                {sec.beats.map((b, i) => <p key={i}>{b.text} <span className="muted small">[{(b.fact_ids || []).join(', ')}]</span></p>)}
              </div>))}
          </Card>
          {s.fact_check && (
            <Card title="Fact-check">
              <p className="muted">Method: {s.fact_check.method}. {s.fact_check.note}</p>
              {s.fact_check.rejected?.length ? (
                <table><thead><tr><th>Rejected claim</th><th>Why</th></tr></thead><tbody>
                  {s.fact_check.rejected.map((r) => <tr key={r.id}><td>{r.claim}</td><td>{r.reasons.join('; ')}</td></tr>)}
                </tbody></table>) : <Empty>No claims rejected.</Empty>}
            </Card>)}
        </>)}
    </>
  )
}
