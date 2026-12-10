// Possible-duplicate grouping for the staff views.
//
// Display only: nothing is written to the database, and every ticket stays a
// separate ticket that staff can work on its own. Rule: a report is a possible
// duplicate when an open, not-deleted ticket at the same place was created in
// the 2 hours before it. Chained reports share the first report as their group
// head, so 30 reports of one problem read as one problem with 30 reports.

export const DUPLICATE_WINDOW_MS = 2 * 60 * 60 * 1000

export type DuplicateLocation = {
  floor_id: number | null
  room_number: string | null
  exact_description: string | null
}

// Each submission inserts its own `locations` row, so location_id never
// matches between two reports. Compare the place instead: floor plus room, or
// floor plus facility name (e.g. "Men's Room") when there is no room. A report
// with only a building or floor is too vague to group and gets no key.
export function locationKey(loc: DuplicateLocation | null | undefined): string | null {
  if (!loc || loc.floor_id == null) return null
  const room = loc.room_number?.trim().toLowerCase()
  if (room) return `${loc.floor_id}|room:${room}`
  const place = loc.exact_description?.trim().toLowerCase()
  if (place) return `${loc.floor_id}|place:${place}`
  return null
}

export type DuplicateCandidate = {
  ticket_id: number
  created_at: string
  key: string | null
  open: boolean
}

// Returns ticket_id -> ticket_id of the first report in its group, for every
// possible duplicate. First reports themselves are not in the map.
export function findPossibleDuplicates(
  tickets: DuplicateCandidate[],
  windowMs: number = DUPLICATE_WINDOW_MS,
): Map<number, number> {
  const sorted = tickets
    .filter((t) => t.open && t.key)
    .map((t) => ({ ...t, time: Date.parse(t.created_at) }))
    .sort((a, b) => a.time - b.time || a.ticket_id - b.ticket_id)

  const headOf = new Map<number, number>()
  const latestAt = new Map<string, { ticket_id: number; time: number }>()
  const result = new Map<number, number>()

  for (const t of sorted) {
    const key = t.key as string
    const prev = latestAt.get(key)
    if (prev && t.time - prev.time <= windowMs) {
      const head = headOf.get(prev.ticket_id) ?? prev.ticket_id
      headOf.set(t.ticket_id, head)
      result.set(t.ticket_id, head)
    } else {
      headOf.set(t.ticket_id, t.ticket_id)
    }
    latestAt.set(key, { ticket_id: t.ticket_id, time: t.time })
  }
  return result
}

// The highest priority among a group's tickets, by the lookup table's level
// (higher level = more urgent). Display only: each ticket keeps its own
// priority in the database. Returns null when no ticket has a priority.
export function highestPriorityId(
  priorityIds: (number | null)[],
  levelOf: Map<number, number>,
): number | null {
  let best: number | null = null
  for (const id of priorityIds) {
    if (id == null || !levelOf.has(id)) continue
    if (best === null || (levelOf.get(id) as number) > (levelOf.get(best) as number)) best = id
  }
  return best
}
