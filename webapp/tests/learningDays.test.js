import assert from 'node:assert/strict'
import test from 'node:test'
import { earnedXP, learningDays, localDay } from '../src/lib/learningDays.js'

test('only unlocked bonuses contribute to the current level', () => {
    const first = { unlocked: true, xp: 50 }
    const track = { unlocked: true, xp: 500 }
    const locked = { unlocked: false, xp: 200 }
    assert.equal(earnedXP(0, [locked]), 0)
    assert.equal(earnedXP(1, [first, locked]), 150)
    assert.equal(earnedXP(4, [first, track, locked]), 950)
})

test('a week of activity expires after a missed day but keeps the badge', () => {
    const days = [4, 1, 3, 2, 5, 7, 6, 7]
    assert.equal(learningDays(days, 7).currentStreak, 7)
    assert.equal(learningDays(days, 8).currentStreak, 7)
    assert.deepEqual(learningDays(days, 9), {
        currentStreak: 0, longestStreak: 7, speedLearner: false,
    })
    assert.equal(learningDays([...days, 9], 9).currentStreak, 1)
})

test('local calendar days stay consecutive across daylight saving time', () => {
    const before = new Date(2026, 2, 8, 0, 1)
    const after = new Date(2026, 2, 9, 0, 1)
    assert.equal(localDay(after) - localDay(before), 1)
})

test('old progress, toggles, persistence and reset keep completion dates consistent', async () => {
    let saved = JSON.stringify({ state: { completedModules: ['1-Old'] }, version: 0 })
    Object.defineProperty(globalThis, 'localStorage', {
        configurable: true,
        value: { getItem: () => saved, setItem: (_, value) => { saved = value } },
    })
    const { useCurriculumStore: store } = await import('../src/lib/store.js')
    const { toggleModule, resetProgress } = store.getState()
    const activity = () => learningDays(store.getState().completionDays)
    assert.deepEqual(store.getState().completedModules, ['1-Old'])
    assert.equal(activity().currentStreak, 0)
    for (let i = 1; i <= 4; i++) toggleModule(1, String(i))
    assert.equal(activity().speedLearner, false)
    toggleModule(1, '5')
    await store.persist.rehydrate()
    assert.equal(activity().speedLearner, true)
    toggleModule(1, '5')
    assert.equal(activity().speedLearner, false)
    resetProgress()
    assert.deepEqual(JSON.parse(saved).state, { completedModules: [], completionDays: {} })
})
