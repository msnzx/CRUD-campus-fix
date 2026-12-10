import { STATUS } from './domain'

// Wording for two states that read wrong in practice.
//
// 1. The AI router sets status ASSIGNED when it picks a department, before any
//    person is assigned. "Assigned" then suggests someone is on it when nobody
//    is yet, so the badge says so when the caller knows there is no assignee.
// 2. A report waits at ai_routing_status PENDING until the backend worker routes
//    it. That normally takes seconds; past ROUTING_DELAY_MS the page says the
//    routing is delayed (a long queue, or the worker is offline) instead of
//    implying it is about to finish.

export const ROUTING_DELAY_MS = 2 * 60 * 1000

/** Badge text override, or null to use the plain status name. */
export function statusLabel(status: string, assigned?: boolean): string | null {
  if (status === STATUS.ASSIGNED && assigned === false) return 'Routed, awaiting staff'
  return null
}

export function isRoutingDelayed(
  ticket: { ai_routing_status: string; created_at: string },
  now: number,
): boolean {
  return (
    ticket.ai_routing_status === 'PENDING' &&
    now - Date.parse(ticket.created_at) >= ROUTING_DELAY_MS
  )
}
