import { useEffect, useState } from 'react'
import { api, getToken, setToken } from '../api'
import { useApi } from '../hooks'
import { Badge, Card, Err } from '../ui'

function SecretField({ name, label, configured, onSaved }) {
  const [v, setV] = useState('')
  const save = (value) => api.put(`/api/secrets/${name}`, { value }).then(() => { setV(''); onSaved() }).catch((e) => alert(e.message))
  return (
    <div className="row">
      <label>{label} <Badge s={configured ? 'active' : 'planned'} /></label>
      <input type="password" autoComplete="off" placeholder={configured ? 'Saved (hidden). Enter a new value to replace.' : 'Not set'} value={v} onChange={(e) => setV(e.target.value)} />
      <button disabled={!v} onClick={() => save(v)}>Save</button>
      {configured && <button className="danger" onClick={() => save('')}>Remove</button>}
    </div>
  )
}

export default function Settings() {
  const [tok, setTok] = useState(getToken())
  const s = useApi('/api/settings')
  const yt = useApi('/api/youtube/status')
  const sched = useApi('/api/schedule')
  const [schedule, setSchedule] = useState(null)
  useEffect(() => { if (sched.data) setSchedule(sched.data) }, [sched.data])
  const flag = new URLSearchParams(location.hash.split('?')[1] || '')

  const connect = () => api.post('/api/youtube/connect').then((r) => { location.href = r.authorization_url }).catch((e) => alert(e.message))
  const disconnect = () => confirm('Disconnect YouTube? Stored tokens are deleted.') && api.post('/api/youtube/disconnect').then(yt.reload)
  const saveSchedule = () => api.put('/api/schedule', schedule).then(sched.reload).catch((e) => alert(e.message))
  const st = s.data
  return (
    <>
      <Card title="Owner token">
        <p className="muted">The token set in the server's CREATOR_OS_OWNER_TOKEN. It is kept only in this browser.</p>
        <div className="row"><input type="password" value={tok} onChange={(e) => setTok(e.target.value)} /><button onClick={() => { setToken(tok); location.reload() }}>Save</button></div>
      </Card>
      <Err error={s.error} />
      <Card title="YouTube channel" right={<Badge s={yt.data?.connected ? 'active' : 'planned'} />}>
        {flag.get('youtube') === 'connected' && <p className="ok">Channel connected.</p>}
        {flag.get('youtube_error') && <p className="error">Connection failed ({flag.get('youtube_error')}). Try again.</p>}
        {yt.data?.connected ? (
          <>
            <p>{yt.data.channel?.title} <span className="muted">{yt.data.channel?.statistics?.subscriberCount} subscribers</span></p>
            {yt.data.error && <p className="error">{yt.data.error}</p>}
            <button className="danger" onClick={disconnect}>Disconnect</button>
          </>
        ) : (
          <>
            <p className="muted">Uses Google's official OAuth sign-in. You sign in on Google's page; this app never sees your password. {yt.data && !yt.data.client_secrets_present && 'First add your OAuth client file (see docs/SETUP.md).'}</p>
            <button className="primary" onClick={connect}>Connect YouTube</button>
          </>
        )}
      </Card>
      {st && (
        <Card title="AI provider keys">
          <p className="muted">Keys are encrypted on the server and never sent back to the browser. Keys set in the server's .env take precedence.</p>
          <SecretField name="gemini_api_key" label="Gemini API key" configured={st.secrets_configured.includes('gemini_api_key') || st.env_secrets.gemini_api_key} onSaved={s.reload} />
          <SecretField name="openrouter_api_key" label="OpenRouter API key" configured={st.secrets_configured.includes('openrouter_api_key') || st.env_secrets.openrouter_api_key} onSaved={s.reload} />
          {!st.encryption_ready && <p className="error">CREATOR_OS_ENCRYPTION_KEY is not set on the server, so keys can't be stored here.</p>}
        </Card>)}
      {st && (
        <Card title="Cost and publishing guards">
          <table><tbody>
            <tr><td>Paid provider calls</td><td>{st.allow_paid_calls ? 'allowed' : 'disabled'}</td></tr>
            <tr><td>Daily / monthly budget</td><td>${st.daily_budget_usd} / ${st.monthly_budget_usd}</td></tr>
            <tr><td>Calibration uploads</td><td>first {st.calibration_uploads} videos as {st.calibration_privacy}</td></tr>
            <tr><td>Public publishing</td><td>{st.public_publishing_enabled ? 'enabled' : 'disabled'}</td></tr>
            <tr><td>Provider order</td><td>LLM: {st.llm_chain} · voice: {st.tts_chain} · images: {st.image_chain}</td></tr>
          </tbody></table>
          <p className="muted">{st.note}</p>
        </Card>)}
      {schedule && (
        <Card title="Automation schedule (UTC)">
          <label><input type="checkbox" checked={schedule.enabled} onChange={(e) => setSchedule({ ...schedule, enabled: e.target.checked })} /> Run scheduled jobs</label>
          <table><tbody>{Object.entries(schedule.jobs).map(([k, j]) => (
            <tr key={k}>
              <td><input type="checkbox" checked={j.active} onChange={(e) => setSchedule({ ...schedule, jobs: { ...schedule.jobs, [k]: { ...j, active: e.target.checked } } })} /></td>
              <td>{j.description}</td>
              <td><input value={j.cron} onChange={(e) => setSchedule({ ...schedule, jobs: { ...schedule.jobs, [k]: { ...j, cron: e.target.value } } })} /></td>
            </tr>))}</tbody></table>
          <button onClick={saveSchedule}>Save schedule</button>
          <p className="muted">Scheduled runs still stop at the approval step; nothing is uploaded without you.</p>
        </Card>)}
    </>
  )
}
