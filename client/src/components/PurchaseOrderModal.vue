<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="isOpen && backlogItem" class="modal-overlay" @click="close">
        <div class="modal-container" @click.stop>
          <div class="modal-header">
            <h3 class="modal-title">
              {{ mode === 'view' ? t('purchaseOrder.viewTitle') : t('purchaseOrder.createTitle') }}
            </h3>
            <button class="close-button" @click="close">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                <path d="M15 5L5 15M5 5L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>

          <div class="modal-body">
            <div class="summary-box">
              <div class="info-grid">
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.order') }}</div>
                  <div class="info-value order-id">{{ backlogItem.order_id }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.sku') }}</div>
                  <div class="info-value sku">{{ backlogItem.item_sku }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.item') }}</div>
                  <div class="info-value">{{ translateProductName(backlogItem.item_name) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.shortage') }}</div>
                  <div class="info-value">{{ t('purchaseOrder.units', { count: shortage }) }}</div>
                </div>
              </div>
            </div>

            <!-- View mode -->
            <template v-if="mode === 'view'">
              <div v-if="loading" class="state-loading">{{ t('purchaseOrder.loading') }}</div>
              <div v-else-if="loadError" class="state-error">{{ loadError }}</div>
              <div v-else-if="purchaseOrder" class="info-grid">
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.poNumber') }}</div>
                  <div class="info-value order-id">{{ purchaseOrder.id }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.status') }}</div>
                  <div class="info-value">{{ purchaseOrder.status }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.supplierName') }}</div>
                  <div class="info-value">{{ purchaseOrder.supplier_name }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.quantity') }}</div>
                  <div class="info-value">{{ purchaseOrder.quantity }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.unitCost') }}</div>
                  <div class="info-value">{{ formatCurrency(purchaseOrder.unit_cost, currentCurrency) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.totalCost') }}</div>
                  <div class="info-value">{{ formatCurrency(purchaseOrder.quantity * purchaseOrder.unit_cost, currentCurrency) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.expectedDeliveryDate') }}</div>
                  <div class="info-value">{{ formatDate(purchaseOrder.expected_delivery_date) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.createdDate') }}</div>
                  <div class="info-value">{{ formatDate(purchaseOrder.created_date) }}</div>
                </div>
                <div v-if="purchaseOrder.notes" class="info-item" style="grid-column: 1 / -1;">
                  <div class="info-label">{{ t('purchaseOrder.notes') }}</div>
                  <div class="info-value notes-text">{{ purchaseOrder.notes }}</div>
                </div>
              </div>
            </template>

            <!-- Create mode -->
            <form v-else id="po-form" @submit.prevent="submit">
              <div class="form-grid">
                <div class="form-field full">
                  <label for="po-supplier">{{ t('purchaseOrder.supplierName') }}</label>
                  <input id="po-supplier" v-model="form.supplier_name" type="text" required />
                </div>
                <div class="form-field">
                  <label for="po-quantity">{{ t('purchaseOrder.quantity') }}</label>
                  <input id="po-quantity" v-model.number="form.quantity" type="number" min="1" step="1" required />
                </div>
                <div class="form-field">
                  <label for="po-cost">{{ t('purchaseOrder.unitCost') }}</label>
                  <input id="po-cost" v-model.number="form.unit_cost" type="number" min="0" step="0.01" required />
                </div>
                <div class="form-field full">
                  <label for="po-date">{{ t('purchaseOrder.expectedDeliveryDate') }}</label>
                  <input id="po-date" v-model="form.expected_delivery_date" type="date" required />
                </div>
                <div class="form-field full">
                  <label for="po-notes">{{ t('purchaseOrder.notes') }}</label>
                  <textarea id="po-notes" v-model="form.notes" rows="3"></textarea>
                </div>
              </div>
              <div v-if="submitError" class="form-error">{{ submitError }}</div>
            </form>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn-secondary" @click="close">{{ t('common.close') }}</button>
            <button
              v-if="mode !== 'view'"
              type="submit"
              form="po-form"
              class="btn-primary"
              :disabled="!isValid || submitting"
            >
              {{ submitting ? t('purchaseOrder.submitting') : t('purchaseOrder.submit') }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrency } from '../utils/currency'

const { t, currentCurrency, translateProductName } = useI18n()

const props = defineProps({
  isOpen: { type: Boolean, default: false },
  backlogItem: { type: Object, default: null },
  mode: { type: String, default: 'create' }
})

const emit = defineEmits(['close', 'po-created'])

const form = reactive({
  supplier_name: '',
  quantity: 1,
  unit_cost: null,
  expected_delivery_date: '',
  notes: ''
})
const submitting = ref(false)
const submitError = ref(null)

const purchaseOrder = ref(null)
const loading = ref(false)
const loadError = ref(null)

const shortage = computed(() => {
  if (!props.backlogItem) return 0
  return props.backlogItem.quantity_needed - props.backlogItem.quantity_available
})

const isValid = computed(() =>
  form.supplier_name.trim() !== '' &&
  Number.isInteger(form.quantity) && form.quantity > 0 &&
  typeof form.unit_cost === 'number' && form.unit_cost >= 0 &&
  form.expected_delivery_date !== ''
)

const resetForm = () => {
  form.supplier_name = ''
  form.quantity = Math.max(shortage.value, 1)
  form.unit_cost = null
  form.expected_delivery_date = ''
  form.notes = ''
  submitError.value = null
  submitting.value = false
}

const loadPurchaseOrder = async () => {
  loading.value = true
  loadError.value = null
  purchaseOrder.value = null
  const itemId = props.backlogItem.id
  try {
    const po = await api.getPurchaseOrderByBacklogItem(itemId)
    // Ignore a stale response if the modal was reopened for another item
    if (props.backlogItem?.id === itemId) purchaseOrder.value = po
  } catch (err) {
    console.error('Failed to load purchase order:', err)
    loadError.value = err.response?.data?.detail || t('purchaseOrder.loadError')
  } finally {
    loading.value = false
  }
}

// Reset / load each time the modal opens
watch(() => props.isOpen, (open) => {
  if (!open || !props.backlogItem) return
  if (props.mode === 'view') {
    loadPurchaseOrder()
  } else {
    resetForm()
  }
}, { immediate: true })

const submit = async () => {
  if (!isValid.value || submitting.value) return
  submitting.value = true
  submitError.value = null
  try {
    const payload = {
      backlog_item_id: props.backlogItem.id,
      supplier_name: form.supplier_name.trim(),
      quantity: form.quantity,
      unit_cost: form.unit_cost,
      expected_delivery_date: form.expected_delivery_date
    }
    const notes = form.notes.trim()
    if (notes) payload.notes = notes
    const po = await api.createPurchaseOrder(payload)
    emit('po-created', po)
  } catch (err) {
    console.error('Failed to create purchase order:', err)
    const detail = err.response?.data?.detail
    // FastAPI validation errors return an array of objects as detail
    submitError.value = typeof detail === 'string' ? detail : t('purchaseOrder.createError')
  } finally {
    submitting.value = false
  }
}

const close = () => emit('close')

const formatDate = (dateString) => {
  if (!dateString) return t('purchaseOrder.notAvailable')
  const date = new Date(dateString)
  if (isNaN(date.getTime())) return t('purchaseOrder.notAvailable')
  return date.toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: var(--color-overlay);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  padding: 1rem;
}

.modal-container {
  background: var(--color-surface);
  border-radius: 12px;
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.15);
  max-width: 700px;
  width: 100%;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 1.5rem;
  border-bottom: 1px solid var(--color-border);
}

.modal-title {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--color-text-strong);
  letter-spacing: -0.025em;
}

.close-button {
  background: none;
  border: none;
  color: var(--color-text-muted);
  cursor: pointer;
  padding: 0.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  transition: all 0.15s ease;
}

.close-button:hover {
  background: var(--color-surface-hover);
  color: var(--color-text-strong);
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: 2rem;
}


















.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.5rem;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.info-label {
  font-size: 0.813rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-muted);
}

.info-value {
  font-size: 0.938rem;
  color: var(--color-text-strong);
  font-weight: 500;
}

.info-value.order-id,
.info-value.sku {
  font-family: 'Monaco', 'Courier New', monospace;
  color: var(--color-primary-text);
}

.modal-footer {
  padding: 1.5rem;
  border-top: 1px solid var(--color-border);
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
}

.btn-secondary {
  padding: 0.625rem 1.25rem;
  background: var(--color-surface-hover);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  font-weight: 500;
  font-size: 0.875rem;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all 0.15s ease;
  font-family: inherit;
}

.btn-secondary:hover {
  background: var(--color-fill);
  border-color: var(--color-border-strong);
}

/* Modal transition animations */
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.2s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-active .modal-container,
.modal-leave-active .modal-container {
  transition: transform 0.2s ease;
}

.modal-enter-from .modal-container,
.modal-leave-to .modal-container {
  transform: scale(0.95);
}

.modal-container { max-width: 600px; }

.summary-box {
  background: var(--color-surface-muted);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  padding: 1rem;
  margin-bottom: 1.5rem;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1rem;
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: 0.375rem;
}

.form-field.full {
  grid-column: 1 / -1;
}

.form-field label {
  font-size: 0.813rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-muted);
}

.form-field input,
.form-field textarea {
  padding: 0.5rem 0.75rem;
  border: 1px solid var(--color-border);
  border-radius: 8px;
  font-size: 0.938rem;
  font-family: inherit;
  color: var(--color-text-strong);
}

.form-field input:focus,
.form-field textarea:focus {
  outline: none;
  border-color: var(--color-border-hover);
}

.form-error,
.state-error {
  margin-top: 1rem;
  padding: 0.75rem 1rem;
  background: var(--color-danger-soft);
  border: 1px solid var(--color-danger-border);
  border-radius: 8px;
  color: var(--badge-danger-fg);
  font-size: 0.875rem;
}

.state-loading {
  color: var(--color-text-muted);
  text-align: center;
  padding: 1.5rem 0;
}

.btn-primary {
  padding: 0.625rem 1.25rem;
  background: var(--color-inverse-bg);
  border: 1px solid var(--color-inverse-bg);
  border-radius: 8px;
  font-weight: 500;
  font-size: 0.875rem;
  color: var(--color-inverse-text);
  cursor: pointer;
  font-family: inherit;
  transition: all 0.15s ease;
}

.btn-primary:hover:not(:disabled) {
  background: var(--color-inverse-hover);
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.notes-text {
  white-space: pre-wrap;
}
</style>
