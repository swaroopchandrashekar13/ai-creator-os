import { useCallback, useEffect, useState } from 'react'
import { api } from './api'

// Fetch a resource, optionally re-polling every `ms` milliseconds.
export function useApi(path, ms = 0) {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)
  const load = useCallback(() => {
    if (!path) return
    api.get(path).then((d) => { setData(d); setError(null) }).catch(setError)
  }, [path])
  useEffect(() => {
    load()
    if (!ms) return
    const id = setInterval(load, ms)
    return () => clearInterval(id)
  }, [load, ms])
  return { data, error, reload: load }
}
