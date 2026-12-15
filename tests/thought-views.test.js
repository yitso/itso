import assert from 'node:assert/strict'
import test from 'node:test'

test('thought views require uninterrupted visibility and only count once per entry', async t => {
  t.mock.timers.enable({ apis: ['setTimeout'] })
  const first = { id: 'thought-2026-12-14-2040' }
  const second = { id: 'thought-2026-12-14-2050' }
  const observed = new Set()
  const events = []
  let intersect
  class MockObserver {
    constructor(callback) { intersect = callback }
    observe(target) { observed.add(target) }
    unobserve(target) { observed.delete(target) }
    disconnect() { observed.clear() }
    takeRecords() { return [] }
  }
  globalThis.IntersectionObserver = MockObserver
  globalThis.window = { IntersectionObserver, gtag: (...args) => events.push(args), _hmt: [] }
  globalThis.document = Object.assign(new EventTarget(), {
    hidden: false,
    getElementById: () => ({ dataset: { ga4: 'G-AB12CD34EF', baidu: '' } }),
    querySelector: () => null,
    querySelectorAll: () => [first, second]
  })
  t.after(() => {
    delete globalThis.IntersectionObserver
    delete globalThis.window
    delete globalThis.document
  })
  await import('../frontend/thought-views.js')
  const show = (target, intersectionRatio) => intersect([{ target, intersectionRatio }])
  const switchTab = hidden => {
    document.hidden = hidden
    document.dispatchEvent(new Event('visibilitychange'))
  }

  show(first, 0.9)
  t.mock.timers.tick(800)
  show(first, 0.5)
  t.mock.timers.tick(1200)
  show(first, 1)
  t.mock.timers.tick(800)
  switchTab(true)
  t.mock.timers.tick(1200)
  switchTab(false)
  assert.deepEqual(observed, new Set([first, second]))

  show(first, 0.51)
  t.mock.timers.tick(999)
  assert.deepEqual(events, [])
  assert.deepEqual(window._hmt, [])
  t.mock.timers.tick(1)
  assert.deepEqual(observed, new Set([second]))
  switchTab(true)
  switchTab(false)
  assert.deepEqual(observed, new Set([second]))
  const third = { id: 'thought-2026-12-13-1520' }
  document.dispatchEvent(new CustomEvent('thoughts:append', { detail: [third] }))
  assert.deepEqual(observed, new Set([second, third]))
  show(first, 1)
  show(second, 1)
  show(third, 1)
  t.mock.timers.tick(1000)
  const ids = ['2026-12-14-2040', '2026-12-14-2050', '2026-12-13-1520']
  assert.deepEqual(events, ids.map(thought_id =>
    ['event', 'thought_view', { thought_id, send_to: 'G-AB12CD34EF' }]))
  assert.deepEqual(window._hmt, ids.map(id => ['_trackEvent', 'thought', 'view', id]))
})
