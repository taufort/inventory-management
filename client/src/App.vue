<template>
  <div class="app">
    <header class="top-nav">
      <div class="nav-container">
        <div class="logo">
          <h1>{{ t('nav.companyName') }}</h1>
          <span class="subtitle">{{ t('nav.subtitle') }}</span>
        </div>
        <nav class="nav-tabs">
          <router-link to="/" :class="{ active: $route.path === '/' }">
            {{ t('nav.overview') }}
          </router-link>
          <router-link to="/inventory" :class="{ active: $route.path === '/inventory' }">
            {{ t('nav.inventory') }}
          </router-link>
          <router-link to="/orders" :class="{ active: $route.path === '/orders' }">
            {{ t('nav.orders') }}
          </router-link>
          <router-link to="/spending" :class="{ active: $route.path === '/spending' }">
            {{ t('nav.finance') }}
          </router-link>
          <router-link to="/demand" :class="{ active: $route.path === '/demand' }">
            {{ t('nav.demandForecast') }}
          </router-link>
          <router-link to="/restocking" :class="{ active: $route.path === '/restocking' }">
            {{ t('nav.restocking') }}
          </router-link>
          <router-link to="/reports" :class="{ active: $route.path === '/reports' }">
            {{ t('nav.reports') }}
          </router-link>
        </nav>
        <LanguageSwitcher />
        <button
          type="button"
          class="theme-toggle"
          :aria-label="theme === 'dark' ? t('theme.toggleToLight') : t('theme.toggleToDark')"
          :title="theme === 'dark' ? t('theme.toggleToLight') : t('theme.toggleToDark')"
          :aria-pressed="theme === 'dark'"
          @click="toggleTheme"
        >
          <svg v-if="theme === 'dark'" width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true">
            <circle cx="10" cy="10" r="3.5" stroke="currentColor" stroke-width="1.5"/>
            <path d="M10 2.5V4.5M10 15.5V17.5M2.5 10H4.5M15.5 10H17.5M4.7 4.7L6.1 6.1M13.9 13.9L15.3 15.3M4.7 15.3L6.1 13.9M13.9 6.1L15.3 4.7" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
          </svg>
          <svg v-else width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true">
            <path d="M16.5 11.5A6.5 6.5 0 0 1 8.5 3.5A6.5 6.5 0 1 0 16.5 11.5Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/>
          </svg>
        </button>
        <ProfileMenu
          @show-profile-details="showProfileDetails = true"
          @show-tasks="showTasks = true"
        />
      </div>
    </header>
    <FilterBar />
    <main class="main-content">
      <router-view />
    </main>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import { useTheme } from './composables/useTheme'
import FilterBar from './components/FilterBar.vue'
import ProfileMenu from './components/ProfileMenu.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import LanguageSwitcher from './components/LanguageSwitcher.vue'

export default {
  name: 'App',
  components: {
    FilterBar,
    ProfileMenu,
    ProfileDetailsModal,
    TasksModal,
    LanguageSwitcher
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const { theme, toggleTheme } = useTheme()
    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    onMounted(loadTasks)

    return {
      t,
      theme,
      toggleTheme,
      showProfileDetails,
      showTasks,
      tasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>

<style>
/*
 * Theme tokens. Light values are the original hardcoded palette.
 * Dark values: slate surfaces, lighter text, darker tinted badge/soft backgrounds.
 * Accent/series colors (#3b82f6, #10b981, #f59e0b, #ef4444, #8b5cf6, #667eea gradients,
 * solid buttons with white text) stay hardcoded in components: they read on both themes.
 */
:root {
  /* Surfaces */
  --color-bg: #f8fafc;
  --color-surface: #ffffff;
  --color-surface-muted: #f8fafc;   /* table head, row hover, subtle panels */
  --color-surface-hover: #f1f5f9;   /* button/list hover, chips */
  --color-fill: #e2e8f0;            /* progress tracks, disabled, dividers drawn as fills */
  --color-overlay: rgba(0, 0, 0, 0.5);
  /* Borders */
  --color-border: #e2e8f0;
  --color-border-subtle: #f1f5f9;   /* row separators */
  --color-border-strong: #cbd5e1;
  --color-border-hover: #94a3b8;
  /* Text */
  --color-text-strong: #0f172a;     /* headings, key figures; also dark-ink series (revenue) */
  --color-text: #1e293b;
  --color-text-secondary: #334155;
  --color-text-label: #475569;
  --color-text-muted: #64748b;
  --color-text-faint: #94a3b8;
  /* Inverse (solid button that flips with the theme) */
  --color-inverse-bg: #0f172a;
  --color-inverse-text: #ffffff;
  --color-inverse-hover: #1e293b;
  /* Accent as text (blue/red/green/orange text needs a lighter shade on dark) */
  --color-primary: #2563eb;         /* solid fills with white text, same in both themes */
  --color-primary-text: #2563eb;
  --color-danger: #dc2626;          /* solid fills with white text, same in both themes */
  --color-danger-text: #dc2626;
  --color-success-text: #059669;
  --color-warning-text: #ea580c;
  --color-positive: #16a34a;
  /* Soft tinted panels and their borders */
  --color-info-soft: #eff6ff;
  --color-info-border: #bfdbfe;
  --color-success-soft: #f0fdf4;
  --color-success-border: #a7f3d0;
  --color-warning-soft: #fffbeb;
  --color-warning-border: #fed7aa;
  --color-danger-soft: #fef2f2;
  --color-danger-border: #fecaca;
  --color-purple-soft: #f5f3ff;
  /* Badges (bg + fg) */
  --badge-success-bg: #d1fae5;
  --badge-success-fg: #065f46;
  --badge-warning-bg: #fed7aa;
  --badge-warning-fg: #92400e;
  --badge-danger-bg: #fecaca;
  --badge-danger-fg: #991b1b;
  --badge-info-bg: #dbeafe;
  --badge-info-fg: #1e40af;
  --badge-neutral-bg: #e0e7ff;
  --badge-neutral-fg: #3730a3;
  /* Lighter badge variant used by Reports (reuses the badge-*-fg for warning/danger text) */
  --color-success-subtle: #dcfce7;
  --color-success-subtle-fg: #166534;
  --color-warning-subtle: #fef3c7;
  --color-danger-subtle: #fee2e2;
}

[data-theme="dark"] {
  color-scheme: dark; /* native inputs, checkboxes, scrollbars */
  --color-bg: #0f172a;
  --color-surface: #1e293b;
  --color-surface-muted: #182236;
  --color-surface-hover: #273449;
  --color-fill: #334155;
  --color-overlay: rgba(0, 0, 0, 0.7);
  --color-border: #334155;
  --color-border-subtle: #2a374c;
  --color-border-strong: #475569;
  --color-border-hover: #64748b;
  --color-text-strong: #f8fafc;
  --color-text: #f1f5f9;
  --color-text-secondary: #cbd5e1;
  --color-text-label: #b4c0d1;
  --color-text-muted: #94a3b8;
  --color-text-faint: #8393ab;
  --color-inverse-bg: #f1f5f9;
  --color-inverse-text: #0f172a;
  --color-inverse-hover: #ffffff;
  --color-primary: #2563eb;
  --color-primary-text: #60a5fa;
  --color-danger: #dc2626;
  --color-danger-text: #f87171;
  --color-success-text: #34d399;
  --color-warning-text: #fb923c;
  --color-positive: #4ade80;
  --color-info-soft: #172a4a;
  --color-info-border: #1e3a6e;
  --color-success-soft: #112a1f;
  --color-success-border: #1f5a43;
  --color-warning-soft: #2d2410;
  --color-warning-border: #6b4416;
  --color-danger-soft: #2f1a1f;
  --color-danger-border: #6b2230;
  --color-purple-soft: #241e3f;
  --badge-success-bg: #064e3b;
  --badge-success-fg: #a7f3d0;
  --badge-warning-bg: #78350f;
  --badge-warning-fg: #fcd34d;
  --badge-danger-bg: #7f1d1d;
  --badge-danger-fg: #fecaca;
  --badge-info-bg: #1e3a8a;
  --badge-info-fg: #bfdbfe;
  --badge-neutral-bg: #312e81;
  --badge-neutral-fg: #c7d2fe;
  --color-success-subtle: #14532d;
  --color-success-subtle-fg: #bbf7d0;
  --color-warning-subtle: #713f12;
  --color-danger-subtle: #7f1d1d;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  background: var(--color-bg);
  color: var(--color-text);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.top-nav {
  background: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
  box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05);
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-container {
  max-width: 1600px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  padding: 0 2rem;
  height: 70px;
}

.nav-container > .nav-tabs {
  margin-left: auto;
  margin-right: 1rem;
}

.nav-container > .language-switcher {
  margin-right: 1rem;
}

.theme-toggle {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0.5rem 0.625rem;
  margin-right: 1rem;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  color: var(--color-text-muted);
}

.theme-toggle:hover {
  background: var(--color-surface-muted);
  border-color: var(--color-border-strong);
}

.theme-toggle:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}

.logo {
  display: flex;
  align-items: baseline;
  gap: 0.75rem;
}

.logo h1 {
  font-size: 1.375rem;
  font-weight: 700;
  color: var(--color-text-strong);
  letter-spacing: -0.025em;
}

.subtitle {
  font-size: 0.813rem;
  color: var(--color-text-muted);
  font-weight: 400;
  padding-left: 0.75rem;
  border-left: 1px solid var(--color-border);
}

.nav-tabs {
  display: flex;
  gap: 0.25rem;
}

.nav-tabs a {
  padding: 0.625rem 1.25rem;
  color: var(--color-text-muted);
  text-decoration: none;
  font-weight: 500;
  font-size: 0.938rem;
  border-radius: 6px;
  transition: all 0.2s ease;
  position: relative;
}

.nav-tabs a:hover {
  color: var(--color-text-strong);
  background: var(--color-surface-hover);
}

.nav-tabs a.active {
  color: var(--color-primary-text);
  background: var(--color-info-soft);
}

.nav-tabs a.active::after {
  content: '';
  position: absolute;
  bottom: -1px;
  left: 0;
  right: 0;
  height: 2px;
  background: var(--color-primary);
}

.main-content {
  flex: 1;
  max-width: 1600px;
  width: 100%;
  margin: 0 auto;
  padding: 1.5rem 2rem;
}

.page-header {
  margin-bottom: 1.5rem;
}

.page-header h2 {
  font-size: 1.875rem;
  font-weight: 700;
  color: var(--color-text-strong);
  margin-bottom: 0.375rem;
  letter-spacing: -0.025em;
}

.page-header p {
  color: var(--color-text-muted);
  font-size: 0.938rem;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1.25rem;
  margin-bottom: 1.5rem;
}

.stat-card {
  background: var(--color-surface);
  padding: 1.25rem;
  border-radius: 10px;
  border: 1px solid var(--color-border);
  transition: all 0.2s ease;
}

.stat-card:hover {
  border-color: var(--color-border-strong);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.06);
}

.stat-label {
  color: var(--color-text-muted);
  font-size: 0.875rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 0.625rem;
}

.stat-value {
  font-size: 2.25rem;
  font-weight: 700;
  color: var(--color-text-strong);
  letter-spacing: -0.025em;
}

.stat-card.warning .stat-value {
  color: var(--color-warning-text);
}

.stat-card.success .stat-value {
  color: var(--color-success-text);
}

.stat-card.danger .stat-value {
  color: var(--color-danger-text);
}

.stat-card.info .stat-value {
  color: var(--color-primary-text);
}

.card {
  background: var(--color-surface);
  border-radius: 10px;
  padding: 1.25rem;
  border: 1px solid var(--color-border);
  margin-bottom: 1.25rem;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 0.875rem;
  border-bottom: 1px solid var(--color-border);
}

.card-title {
  font-size: 1.125rem;
  font-weight: 700;
  color: var(--color-text-strong);
  letter-spacing: -0.025em;
}

.table-container {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: var(--color-surface-muted);
  border-top: 1px solid var(--color-border);
  border-bottom: 1px solid var(--color-border);
}

th {
  text-align: left;
  padding: 0.5rem 0.75rem;
  font-weight: 600;
  color: var(--color-text-label);
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

td {
  padding: 0.5rem 0.75rem;
  border-top: 1px solid var(--color-border-subtle);
  color: var(--color-text-secondary);
  font-size: 0.875rem;
}

tbody tr {
  transition: background-color 0.15s ease;
}

tbody tr:hover {
  background: var(--color-surface-muted);
}

.badge {
  display: inline-block;
  padding: 0.313rem 0.75rem;
  border-radius: 6px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.025em;
}

.badge.success {
  background: var(--badge-success-bg);
  color: var(--badge-success-fg);
}

.badge.warning {
  background: var(--badge-warning-bg);
  color: var(--badge-warning-fg);
}

.badge.danger {
  background: var(--badge-danger-bg);
  color: var(--badge-danger-fg);
}

.badge.info {
  background: var(--badge-info-bg);
  color: var(--badge-info-fg);
}

.badge.increasing {
  background: var(--badge-success-bg);
  color: var(--badge-success-fg);
}

.badge.decreasing {
  background: var(--badge-danger-bg);
  color: var(--badge-danger-fg);
}

.badge.stable {
  background: var(--badge-neutral-bg);
  color: var(--badge-neutral-fg);
}

.badge.high {
  background: var(--badge-danger-bg);
  color: var(--badge-danger-fg);
}

.badge.medium {
  background: var(--badge-warning-bg);
  color: var(--badge-warning-fg);
}

.badge.low {
  background: var(--badge-info-bg);
  color: var(--badge-info-fg);
}

.loading {
  text-align: center;
  padding: 3rem;
  color: var(--color-text-muted);
  font-size: 0.938rem;
}

.error {
  background: var(--color-danger-soft);
  border: 1px solid var(--color-danger-border);
  color: var(--badge-danger-fg);
  padding: 1rem;
  border-radius: 8px;
  margin: 1rem 0;
  font-size: 0.938rem;
}
</style>
