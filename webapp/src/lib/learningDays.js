// Use local calendar dates so daylight-saving changes do not break a streak.
export function localDay(date = new Date()) {
    return Date.UTC(date.getFullYear(), date.getMonth(), date.getDate()) / 86400000
}

export function learningDays(completionDays, today = localDay()) {
    const counts = new Map()
    for (const day of Object.values(completionDays)) {
        if (Number.isInteger(day) && day <= today) {
            counts.set(day, (counts.get(day) ?? 0) + 1)
        }
    }

    // No finite day follows this value, so the first completion starts a new streak.
    let previous = -Infinity
    let run = 0
    let longestStreak = 0
    for (const day of [...counts.keys()].sort((a, b) => a - b)) {
        run = day === previous + 1 ? run + 1 : 1
        longestStreak = Math.max(longestStreak, run)
        previous = day
    }
    return {
        currentStreak: previous >= today - 1 ? run : 0,
        longestStreak,
        speedLearner: [...counts.values()].some(count => count >= 5),
    }
}

export function earnedXP(moduleCount, achievements) {
    const bonus = achievements.reduce((sum, badge) => sum + (badge.unlocked ? badge.xp : 0), 0)
    return moduleCount * 100 + bonus
}
