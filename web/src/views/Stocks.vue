<template>
  <div class="stocks-page">
    <h1 class="page-title">股票持仓</h1>

    <el-row :gutter="20" class="summary-row">
      <el-col :span="6">
        <ReturnCard label="股票总市值" :value="summary.totalMarketValue" />
      </el-col>
      <el-col :span="6">
        <ReturnCard label="总成本" :value="-summary.totalCost" />
      </el-col>
      <el-col :span="6">
        <ReturnCard label="累计收益" :value="summary.totalReturn" :rate="summary.totalReturnRate" />
      </el-col>
      <el-col :span="6">
        <ReturnCard label="今日收益" :value="summary.dailyReturn" />
      </el-col>
    </el-row>

    <el-card class="table-card">
      <template #header>
        <span>持仓明细</span>
      </template>
      <HoldingTable :data="stocks" type="stock" />
    </el-card>

    <el-card class="chart-card">
      <template #header>
        <span>价格走势</span>
      </template>
      <div class="stock-selector">
        <el-radio-group v-model="selectedStock" size="small">
          <el-radio-button
            v-for="stock in stocks"
            :key="stock.code"
            :label="stock.code"
          >
            {{ stock.name }}
          </el-radio-button>
        </el-radio-group>
      </div>
      <StockChart :data="stockHistoryData" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import ReturnCard from '../components/ReturnCard.vue'
import HoldingTable from '../components/HoldingTable.vue'
import StockChart from '../components/StockChart.vue'
import { getStocks, getStockHistory } from '../api/stocks'

const stocks = ref([])
const summary = ref({})
const selectedStock = ref('')
const stockHistoryData = ref([])

async function loadStocks() {
  try {
    const res = await getStocks()
    const data = res.data.data
    stocks.value = data.stocks
    summary.value = {
      totalMarketValue: data.totalMarketValue,
      totalCost: data.totalCost,
      totalReturn: data.totalReturn,
      totalReturnRate: data.totalReturnRate,
      dailyReturn: data.stocks.reduce((sum, s) => sum + (s.dailyReturn || 0), 0)
    }
    if (stocks.value.length > 0) {
      selectedStock.value = stocks.value[0].code
    }
  } catch (error) {
    console.error('加载股票数据失败:', error)
  }
}

async function loadHistory() {
  if (!selectedStock.value) return
  try {
    const res = await getStockHistory(selectedStock.value, 90)
    stockHistoryData.value = res.data.data.history || []
  } catch (error) {
    console.error('加载历史数据失败:', error)
  }
}

watch(selectedStock, () => {
  loadHistory()
})

onMounted(() => {
  loadStocks()
})
</script>

<style scoped>
.page-title {
  font-size: 24px;
  margin-bottom: 20px;
}
.summary-row {
  margin-bottom: 20px;
}
.table-card {
  margin-bottom: 20px;
}
.chart-card {
  margin-bottom: 20px;
}
.stock-selector {
  margin-bottom: 20px;
  text-align: center;
}
</style>
