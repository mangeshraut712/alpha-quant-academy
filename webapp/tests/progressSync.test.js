import assert from 'node:assert/strict'
import test from 'node:test'

test('stale tabs preserve other modules, removals and resets without echoing storage events', async () => {
    let saved = null
    let writes = 0
    const listeners = []
    const key = 'aqa-curriculum-progress'
    Object.defineProperty(globalThis, 'localStorage', {
        configurable: true,
        value: { getItem: () => saved, setItem: (_, data) => { saved = data; writes++ } },
    })
    globalThis.window = { addEventListener: (type, callback) => {
        if (type === 'storage') listeners.push(callback)
    } }
    const tab = async id => (await import(`../src/lib/store.js?tab=${id}`)).useCurriculumStore
    const first = await tab(1)
    const second = await tab(2)
    const toggle = (store, name) => store.getState().toggleModule(1, name)
    const completed = store => store.getState().completedModules
    const notify = (key, newValue) => listeners.forEach(fn => fn({ key, newValue, storageArea: localStorage }))
    toggle(first, 'Basics')
    const stale = saved
    toggle(second, 'Structures')
    assert.deepEqual(completed(second), ['1-Basics', '1-Structures'])
    notify(key, stale)
    assert.deepEqual(completed(first), completed(second))
    assert.equal(writes, 2)
    toggle(first, 'Basics')
    toggle(second, 'Loops')
    assert.deepEqual(completed(second), ['1-Structures', '1-Loops'])
    first.getState().resetProgress()
    notify(key, stale)
    assert.deepEqual(completed(second), [])
    toggle(first, 'Basics')
    toggle(second, 'Basics')
    assert.deepEqual(completed(second), ['1-Basics'])
    saved = null
    notify(null, null)
    assert.deepEqual(completed(first), [])
    assert.deepEqual(completed(second), [])
    assert.equal(saved, null)
})
