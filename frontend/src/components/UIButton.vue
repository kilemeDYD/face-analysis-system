<template>
  <button class="ui-btn" :class="type" :disabled="disabled">
    <slot />
  </button>
</template>

<script setup>
defineProps({
  type: {
    type: String,
    default: 'primary', // or 'danger'
  },
  disabled: Boolean
})
</script>

<style scoped>
.ui-btn {
  padding: 10px 24px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.3s ease;
}

.ui-btn.primary {
  background: var(--primary-color);
  color: white;
}
.ui-btn.primary:hover:enabled {
  background: #3da978;
}

.ui-btn.danger {
  background: var(--danger-color);
  color: white;
}
.ui-btn.danger:hover:enabled {
  background: #d9534f;
}

.ui-btn:disabled {
  background: #ccc;
  cursor: not-allowed;
}
</style>
