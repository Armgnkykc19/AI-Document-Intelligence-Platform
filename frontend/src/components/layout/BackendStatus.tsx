import { useEffect, useState } from 'react'

import { getHealth } from '../../api/health'

type BackendState =
  | 'checking'
  | 'healthy'
  | 'unavailable'

function BackendStatus() {
  const [state, setState] = useState<BackendState>(
    'checking',
  )

  useEffect(() => {
    let isMounted = true

    async function checkHealth() {
      try {
        const response = await getHealth()

        if (!isMounted) {
          return
        }

        setState(
          response.status === 'healthy'
            ? 'healthy'
            : 'unavailable',
        )
      } catch {
        if (isMounted) {
          setState('unavailable')
        }
      }
    }

    void checkHealth()

    return () => {
      isMounted = false
    }
  }, [])

  const label =
    state === 'checking'
      ? 'Checking backend'
      : state === 'healthy'
        ? 'Backend online'
        : 'Backend unavailable'

  return (
    <div
      className={`backend-status backend-status--${state}`}
      role="status"
      aria-live="polite"
    >
      <span
        className="backend-status__indicator"
        aria-hidden="true"
      />

      <span>{label}</span>
    </div>
  )
}

export default BackendStatus
