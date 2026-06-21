<template>
  <el-card class="return-card" :body-style="{ padding: '20px' }">
    <div class="label">{{ label }}</div>
    <div class="value" :class="{ positive: isPositive, negative: !isPositive }">
      {{ formattedValue }}
    </div>
    <div v-if="rate !== undefined" class="rate" :class="{ positive: isPositive, negative: !isPositive }">
      {{ formatPercent(rate) }}
    </div>
  </el-card>
</template>

<script setup>
import { computed } from 'vue'
import { formatCurrency, formatPercent } from '../utils/format'

const props = defineProps({
  label: String,
  value: Number,
  rate: Number
})

const isPositive = computed(() => (props.value || 0) >= 0)
const formattedValue = computed(() => formatCurrency(props.value))
</script>

<style scoped>
.return-card {
  text-align: center;
}
.label {
  font-size: 14px;
  color: #888;
  margin-bottom: 8px;
}
.value {
  font-size: 28px;
  font-weight: bold;
  margin-bottom: 4px;
}
.rate {
  font-size: 16px;
}
.positive {
  color: #f5222d;
}
.negative {
  color: #52c41a;
}
</style>
