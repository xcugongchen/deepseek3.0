<template>
  <el-table :data="data" stripe style="width: 100%" class="holding-table">
    <el-table-column prop="code" label="代码" width="100" />
    <el-table-column prop="name" label="名称" width="140" />
    <el-table-column v-if="showCategory" prop="category" label="类型" width="100" />
    <el-table-column prop="shares" label="持有数量" align="right">
      <template #default="{ row }">
        {{ formatNumber(row.shares, 0) }}
      </template>
    </el-table-column>
    <el-table-column :label="costLabel" align="right">
      <template #default="{ row }">
        {{ formatNumber(row[costField], 4) }}
      </template>
    </el-table-column>
    <el-table-column :label="priceLabel" align="right">
      <template #default="{ row }">
        <span :class="getPriceClass(row)">
          {{ formatNumber(row[priceField], 4) }}
        </span>
      </template>
    </el-table-column>
    <el-table-column prop="marketValue" label="市值" align="right">
      <template #default="{ row }">
        {{ formatCurrencyNoSign(row.marketValue) }}
      </template>
    </el-table-column>
    <el-table-column label="累计收益" align="right">
      <template #default="{ row }">
        <span :class="getReturnClass(row.totalReturn)">
          {{ formatCurrency(row.totalReturn) }}
        </span>
      </template>
    </el-table-column>
    <el-table-column label="收益率" align="right">
      <template #default="{ row }">
        <span :class="getReturnClass(row.returnRate)">
          {{ formatPercent(row.returnRate) }}
        </span>
      </template>
    </el-table-column>
    <el-table-column label="日收益" align="right">
      <template #default="{ row }">
        <span :class="getReturnClass(row.dailyReturn)">
          {{ formatCurrency(row.dailyReturn) }}
        </span>
      </template>
    </el-table-column>
  </el-table>
</template>

<script setup>
import { formatCurrency, formatCurrencyNoSign, formatPercent, formatNumber } from '../utils/format'

const props = defineProps({
  data: { type: Array, default: () => [] },
  type: { type: String, default: 'fund' }
})

const showCategory = props.type === 'fund'
const costLabel = props.type === 'fund' ? '成本净值' : '成本价'
const costField = props.type === 'fund' ? 'costNav' : 'costPrice'
const priceLabel = props.type === 'fund' ? '最新净值' : '最新价'
const priceField = props.type === 'fund' ? 'currentNav' : 'currentPrice'

function getPriceClass(row) {
  const current = row[priceField]
  const cost = row[costField]
  if (current > cost) return 'up'
  if (current < cost) return 'down'
  return ''
}

function getReturnClass(value) {
  if (value > 0) return 'up'
  if (value < 0) return 'down'
  return ''
}
</script>

<style scoped>
.holding-table :deep(.up) {
  color: #f5222d;
  font-weight: bold;
}
.holding-table :deep(.down) {
  color: #52c41a;
  font-weight: bold;
}
</style>
