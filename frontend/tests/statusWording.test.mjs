import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { runInNewContext } from 'node:vm'
import ts from 'typescript'

function load(file, modules = {}) {
  const source = readFileSync(new URL(`../src/lib/${file}`, import.meta.url), 'utf8')
  const { outputText } = ts.transpileModule(source, {
    compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020 },
  })
  const exports = {}
  runInNewContext(outputText, {
    exports,
    require(name) {
      if (!(name in modules)) throw new Error(`unexpected import ${name}`)
      return modules[name]
    },
  })
  return exports
}

const domain = load('domain.ts')
const wording = load('statusWording.ts', { './domain': domain })

test('ASSIGNED with no assignee reads as routed, not assigned', () => {
  assert.equal(wording.statusLabel('ASSIGNED', false), 'Routed, awaiting staff')
  assert.equal(wording.statusLabel('ASSIGNED', true), null)
  // Unknown assignment (e.g. not loaded yet) keeps the plain name.
  assert.equal(wording.statusLabel('ASSIGNED'), null)
  assert.equal(wording.statusLabel('IN_PROGRESS', false), null)
})

test('routing counts as delayed only while PENDING and after two minutes', () => {
  const created = Date.UTC(2026, 11, 10, 12, 0, 0)
  const ticket = (status) => ({ ai_routing_status: status, created_at: new Date(created).toISOString() })
  assert.equal(wording.isRoutingDelayed(ticket('PENDING'), created + 119_000), false)
  assert.equal(wording.isRoutingDelayed(ticket('PENDING'), created + 120_000), true)
  assert.equal(wording.isRoutingDelayed(ticket('AUTO_ROUTED'), created + 600_000), false)
  assert.equal(wording.isRoutingDelayed(ticket('FAILED'), created + 600_000), false)
})
