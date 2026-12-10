<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="budget-control card">
        <label for="budget-slider" class="budget-label">
          {{ t('restocking.budgetLabel') }}:
          <strong>{{ formatCurrency(budget, currentCurrency) }}</strong>
        </label>
        <input
          id="budget-slider"
          v-model.number="budget"
          type="range"
          min="0"
          :max="maxBudget"
          :step="BUDGET_STEP"
          :aria-label="t('restocking.budgetLabel')"
          :aria-valuetext="formatCurrency(budget, currentCurrency)"
          class="budget-slider"
        />
        <div class="budget-range">
          <span>{{ formatCurrency(0, currentCurrency) }}</span>
          <span>{{ formatCurrency(maxBudget, currentCurrency) }}</span>
        </div>
      </div>

      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.budget') }}</div>
          <div class="stat-value">{{ formatCurrency(budget, currentCurrency) }}</div>
        </div>
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.allocated') }}</div>
          <div class="stat-value">{{ formatCurrencyWithDecimals(allocated, currentCurrency, 2) }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">{{ t('restocking.remaining') }}</div>
          <div class="stat-value">{{ formatCurrencyWithDecimals(remaining, currentCurrency, 2) }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('restocking.leadTime') }}</div>
          <div class="stat-value">{{ t('restocking.days', { days: leadTime }) }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('restocking.title') }}</h3>
        </div>
        <div class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.item') }}</th>
                <th>{{ t('restocking.table.trend') }}</th>
                <th>{{ t('restocking.table.need') }}</th>
                <th>{{ t('restocking.table.quantity') }}</th>
                <th>{{ t('restocking.table.unitCost') }}</th>
                <th>{{ t('restocking.table.lineTotal') }}</th>
                <th>{{ t('restocking.table.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="selectedItems.length === 0">
                <td colspan="8" class="empty-state">{{ t('restocking.noItems') }}</td>
              </tr>
              <tr v-for="item in selectedItems" :key="item.sku">
                <td><strong>{{ item.sku }}</strong></td>
                <td>{{ translateProductName(item.name) }}</td>
                <td>
                  <span :class="['badge', item.trend]">{{ t(`trends.${item.trend}`) }}</span>
                </td>
                <td>{{ item.need }}</td>
                <td><strong>{{ item.quantity }}</strong></td>
                <td>{{ formatCurrencyWithDecimals(item.unit_cost, currentCurrency, 2) }}</td>
                <td><strong>{{ formatCurrencyWithDecimals(item.lineTotal, currentCurrency, 2) }}</strong></td>
                <td>{{ t('restocking.days', { days: item.lead_time_days }) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="order-actions">
        <button
          type="button"
          class="place-order-btn"
          :disabled="selectedItems.length === 0 || submitting || !!confirmation"
          @click="placeOrder"
        >
          {{ submitting ? t('restocking.placing') : t('restocking.placeOrder') }}
        </button>
      </div>

      <div v-if="submitError" class="error">{{ submitError }}</div>
      <div v-if="confirmation" class="confirmation" role="status">
        {{ t('restocking.success', { orderNumber: confirmation.order_number }) }}
        <router-link to="/orders">{{ t('restocking.viewOrders') }}</router-link>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrency, formatCurrencyWithDecimals } from '../utils/currency'

const BUDGET_STEP = 500

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency, translateProductName } = useI18n()

    const loading = ref(true)
    const error = ref(null)
    const forecasts = ref([])
    const budget = ref(0)
    const submitting = ref(false)
    const submitError = ref(null)
    const confirmation = ref(null)

    // Global filters (FilterBar) are intentionally ignored: most forecast SKUs
    // do not exist in inventory, so filtering by warehouse/category would hide
    // nearly every row.

    // Units to buy = forecasted demand above current demand (never negative)
    const needs = computed(() => {
      return forecasts.value
        .map(f => ({
          sku: f.item_sku,
          name: f.item_name,
          trend: f.trend,
          unit_cost: f.unit_cost,
          lead_time_days: f.lead_time_days,
          need: Math.max(f.forecasted_demand - f.current_demand, 0)
        }))
        .filter(n => n.need > 0)
    })

    const maxBudget = computed(() => {
      const total = needs.value.reduce((sum, n) => sum + n.need * n.unit_cost, 0)
      return Math.ceil(total / BUDGET_STEP) * BUDGET_STEP
    })

    // Recommendation rule:
    // 1. Priority: 'increasing' trend first, then larger need * unit_cost first.
    // 2. Walk the list; if the full need fits in the remaining budget, take it all.
    // 3. Otherwise buy floor(remaining / unit_cost) units (if >= 1) and keep going,
    //    since cheaper items further down may still fit.
    // Amounts are computed in integer cents to avoid float drift skipping exact fits.
    const toCents = (usd) => Math.round(usd * 100)

    const allocation = computed(() => {
      const ranked = [...needs.value].sort((a, b) => {
        const aInc = a.trend === 'increasing' ? 0 : 1
        const bInc = b.trend === 'increasing' ? 0 : 1
        if (aInc !== bInc) return aInc - bInc
        return b.need * b.unit_cost - a.need * a.unit_cost
      })

      let remainingCents = toCents(budget.value)
      let allocatedCents = 0
      const items = []
      for (const item of ranked) {
        const unitCents = toCents(item.unit_cost)
        if (unitCents <= 0) continue
        const quantity = item.need * unitCents <= remainingCents
          ? item.need
          : Math.floor(remainingCents / unitCents)
        if (quantity < 1) continue
        const lineCents = quantity * unitCents
        remainingCents -= lineCents
        allocatedCents += lineCents
        items.push({ ...item, quantity, lineTotal: lineCents / 100 })
      }
      return { items, allocatedCents, remainingCents }
    })

    const selectedItems = computed(() => allocation.value.items)
    const allocated = computed(() => allocation.value.allocatedCents / 100)
    const remaining = computed(() => allocation.value.remainingCents / 100)
    // The order arrives when its slowest item does
    const leadTime = computed(() => Math.max(0, ...selectedItems.value.map(i => i.lead_time_days)))

    const loadForecasts = async () => {
      try {
        loading.value = true
        error.value = null
        forecasts.value = await api.getDemandForecasts()
        // Default budget: half of the max, rounded to the slider step
        budget.value = Math.round(maxBudget.value / 2 / BUDGET_STEP) * BUDGET_STEP
      } catch (err) {
        error.value = t('restocking.errors.load')
        console.error(err)
      } finally {
        loading.value = false
      }
    }

    const placeOrder = async () => {
      if (selectedItems.value.length === 0 || submitting.value) return
      submitting.value = true
      submitError.value = null
      confirmation.value = null
      try {
        confirmation.value = await api.createRestockingOrder({
          budget: budget.value,
          items: selectedItems.value.map(i => ({ sku: i.sku, quantity: i.quantity }))
        })
      } catch (err) {
        const status = err.response?.status
        const detail = err.response?.data?.detail
        if (status === 400 && typeof detail === 'string' && detail.includes('budget')) {
          submitError.value = t('restocking.errors.overBudget')
        } else if (status === 400 || status === 422) {
          submitError.value = t('restocking.errors.invalid')
        } else {
          submitError.value = t('restocking.errors.generic')
        }
      } finally {
        submitting.value = false
      }
    }

    // A new budget means a new order: drop the old confirmation/error so the button re-enables
    watch(budget, () => {
      confirmation.value = null
      submitError.value = null
    })

    onMounted(loadForecasts)

    return {
      t,
      BUDGET_STEP,
      currentCurrency,
      formatCurrency,
      formatCurrencyWithDecimals,
      translateProductName,
      loading,
      error,
      budget,
      maxBudget,
      selectedItems,
      allocated,
      remaining,
      leadTime,
      submitting,
      submitError,
      confirmation,
      placeOrder
    }
  }
}
</script>

<style scoped>
.budget-control {
  padding: 1.25rem 1.5rem;
  margin-bottom: 1.5rem;
}

.budget-label {
  display: block;
  font-size: 0.875rem;
  color: var(--color-text-muted);
  margin-bottom: 0.75rem;
}

.budget-label strong {
  color: var(--color-text-strong);
  font-size: 1.125rem;
}

.budget-slider {
  width: 100%;
  accent-color: var(--color-inverse-bg);
}

.budget-range {
  display: flex;
  justify-content: space-between;
  font-size: 0.75rem;
  color: var(--color-text-muted);
  margin-top: 0.25rem;
}

.empty-state {
  text-align: center;
  color: var(--color-text-muted);
  padding: 1.5rem;
}

.order-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 1rem;
}

.place-order-btn {
  /* Solid dark button in light mode, light button in dark mode */
  background: var(--color-inverse-bg);
  color: var(--color-inverse-text);
  border: 1px solid var(--color-inverse-bg);
  border-radius: 6px;
  padding: 0.625rem 1.25rem;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.place-order-btn:hover:not(:disabled) {
  background: var(--color-inverse-hover);
}

.place-order-btn:disabled {
  background: var(--color-fill);
  border-color: var(--color-border);
  color: var(--color-text-muted);
  cursor: not-allowed;
}

.confirmation {
  margin-top: 1rem;
  padding: 0.75rem 1rem;
  background: var(--badge-success-bg);
  border: 1px solid #10b981;
  border-radius: 6px;
  color: var(--badge-success-fg);
  font-size: 0.875rem;
}

.confirmation a {
  margin-left: 0.75rem;
  font-weight: 600;
  color: var(--color-text-strong);
}
</style>
