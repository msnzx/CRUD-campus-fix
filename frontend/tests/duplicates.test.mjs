import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { runInNewContext } from 'node:vm'
import ts from 'typescript'

const source = readFileSync(new URL('../src/lib/duplicates.ts', import.meta.url), 'utf8')
const { outputText } = ts.transpileModule(source, {
  compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020 },
})
const lib = {}
runInNewContext(outputText, { exports: lib })

// Values cross a vm realm, so compare plain JSON copies.
const plain = (value) => JSON.parse(JSON.stringify(value))
const groups = (tickets) => plain([...lib.findPossibleDuplicates(tickets)])
const at = (minutes) => new Date(Date.UTC(2026, 11, 10, 12, 0) + minutes * 60_000).toISOString()
const t = (ticket_id, minutes, key = '7|room:211', open = true) => ({ ticket_id, created_at: at(minutes), key, open })

test('location key: floor plus room, or floor plus facility, else none', () => {
  assert.equal(lib.locationKey({ floor_id: 7, room_number: ' 211 ', exact_description: null }), '7|room:211')
  assert.equal(lib.locationKey({ floor_id: 7, room_number: 'B2', exact_description: 'ignored' }), '7|room:b2')
  assert.equal(lib.locationKey({ floor_id: 7, room_number: '', exact_description: "Men's Room" }), "7|place:men's room")
  assert.equal(lib.locationKey({ floor_id: 7, room_number: null, exact_description: null }), null)
  assert.equal(lib.locationKey({ floor_id: null, room_number: '211', exact_description: null }), null)
  assert.equal(lib.locationKey(null), null)
})

test('thirty reports of one room group under the first report', () => {
  const tickets = Array.from({ length: 30 }, (_, i) => t(100 + i, i / 3))
  const result = groups(tickets.reverse())
  assert.equal(result.length, 29)
  assert.ok(result.every(([, head]) => head === 100))
})

test('different rooms, closed tickets and missing keys are never grouped', () => {
  assert.deepEqual(groups([t(1, 0), t(2, 5, '7|room:215')]), [])
  assert.deepEqual(groups([t(1, 0, '7|room:211', false), t(2, 5)]), [])
  assert.deepEqual(groups([t(1, 0, null), t(2, 5, null)]), [])
})

test('the 2-hour window counts from the latest open report at that place', () => {
  assert.deepEqual(groups([t(1, 0), t(2, 121)]), [])
  assert.deepEqual(groups([t(1, 0), t(2, 120)]), [[2, 1]])
  // A chain of reports each within 2 hours keeps the first report as head.
  assert.deepEqual(groups([t(1, 0), t(2, 100), t(3, 200)]), [[2, 1], [3, 1]])
})

test('same-second reports are ordered by ticket id', () => {
  assert.deepEqual(groups([t(9, 0), t(8, 0)]), [[9, 8]])
})

test('group priority is the highest level in the group, ignoring unset ones', () => {
  // ids: 1 LOW (level 1), 2 MEDIUM (2), 3 HIGH (3), 4 URGENT (4)
  const levels = new Map([[1, 1], [2, 2], [3, 3], [4, 4]])
  assert.equal(lib.highestPriorityId([2, 3, 2, null], levels), 3)
  assert.equal(lib.highestPriorityId([null, 1], levels), 1)
  assert.equal(lib.highestPriorityId([4, 3], levels), 4)
  assert.equal(lib.highestPriorityId([null, null], levels), null)
  assert.equal(lib.highestPriorityId([99, 2], levels), 2)
})
