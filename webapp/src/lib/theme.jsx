import { createContext, useContext, useEffect, useState, useCallback, useSyncExternalStore } from 'react'

const ThemeContext = createContext(undefined)

const darkQuery = '(prefers-color-scheme: dark)'
const systemIsDark = () => window.matchMedia(darkQuery).matches

function subscribeToScheme(notify) {
    const media = window.matchMedia(darkQuery)
    media.addEventListener('change', notify)
    return () => media.removeEventListener('change', notify)
}

export function ThemeProvider({ children, defaultTheme = 'system', storageKey = 'aqa-theme' }) {
    const [theme, setTheme] = useState(() => {
        if (typeof window !== 'undefined') {
            return localStorage.getItem(storageKey) || defaultTheme
        }
        return defaultTheme
    })

    const prefersDark = useSyncExternalStore(subscribeToScheme, systemIsDark, () => false)
    const isDark = theme === 'dark' || (theme === 'system' && prefersDark)

    useEffect(() => {
        const root = window.document.documentElement
        root.classList.toggle('light', !isDark)
        root.classList.toggle('dark', isDark)
    }, [isDark])

    const setThemeAndStore = useCallback((newTheme) => {
        localStorage.setItem(storageKey, newTheme)
        setTheme(newTheme)
    }, [storageKey])

    const toggleTheme = useCallback(() => {
        setThemeAndStore(isDark ? 'light' : 'dark')
    }, [isDark, setThemeAndStore])

    const value = {
        theme,
        setTheme: setThemeAndStore,
        toggleTheme,
        isDark,
    }

    return (
        <ThemeContext.Provider value={value}>
            {children}
        </ThemeContext.Provider>
    )
}

export function useTheme() {
    const context = useContext(ThemeContext)
    if (context === undefined) {
        throw new Error('useTheme must be used within a ThemeProvider')
    }
    return context
}
