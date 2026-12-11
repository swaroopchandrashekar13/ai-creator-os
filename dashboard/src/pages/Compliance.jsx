import { useApi } from '../hooks'
import { Badge, Card, Checks, Empty, Err, when } from '../ui'

export default function Compliance() {
  const { data, error } = useApi('/api/compliance', 10000)
  if (!data) return <Err error={error} />
  if (!data.length) return <Empty>No compliance reports yet.</Empty>
  return data.map((c) => (
    <Card key={c.id} title={`Video ${c.video_id.slice(-8)} · run ${c.run_id.slice(-8)}`} right={<span className="muted">{when(c.created_at)} <Badge s={c.passed ? 'passed' : 'failed'} /></span>}>
      <Checks checks={c.checks} />
    </Card>
  ))
}
