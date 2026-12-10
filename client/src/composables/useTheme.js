import { ref } from 'vue'

const STORAGE_KEY = 'theme'

// Saved choice wins, otherwise follow the OS preference
const getInitialTheme = () => {
  const saved = localStorage.getItem(STORAGE_KEY)
  if (saved === 'light' || saved === 'dark') return saved
  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

const applyTheme = (value) => {
  document.documentElement.setAttribute('data-theme', value)
}

// Shared state (singleton pattern). Applied at module load so the attribute
// is set before the first paint (main.js imports this before mounting).
const theme = ref(getInitialTheme())
applyTheme(theme.value)

export function useTheme() {
  const toggleTheme = () => {
    theme.value = theme.value === 'dark' ? 'light' : 'dark'
    localStorage.setItem(STORAGE_KEY, theme.value)
    applyTheme(theme.value)
  }

  return { theme, toggleTheme }
}
