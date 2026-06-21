<template>
  <div class="funds-page">
    <h1 class="page-title">基金持仓</h1>

    <el-row :gutter="20" class="summary-row">
      <el-col :span="6">
        <ReturnCard label="基金总市值" :value="summary.totalMarketValue" />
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
      <HoldingTable :data="funds" type="fund" />
    </el-card>

    <el-card class="chart-card">
      <template #header>
        <span>净值走势</span>
      </template>
      <div class="fund-selector">
        <el-radio-group v-model="selectedFund" size="small">
          <el-radio-button
            v-for="fund in funds"
            :key="fund.code"
            :label="fund.code"
          >
            {{ fund.name }}
          </el-radio-button>
        </el-radio-group>
      </div>
      <FundChart :data="historyData" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import ReturnCard from '../components/ReturnCard.vue'
import HoldingTable from '../components/HoldingTable.vue'
import FundChart from '../components/FundChart.vue'
import { getFunds, getFundHistory } from '../api/funds'

const funds = ref([])
const summary = ref({})
const selectedFund = ref('')
const historyData = ref([])

async function loadFunds() {
  try {
    const res = await getFunds()
    const data = res.data.data
    funds.value = data.funds
    summary.value = {
      totalMarketValue: data.totalMarketValue,
      totalCost: data.totalCost,
      totalReturn: data.totalReturn,
      totalReturnRate: data.totalReturnRate,
      dailyReturn: data.funds.reduce((sum, f) => sum + (f.dailyReturn || 0), 0)
    }
    if (funds.value.length > 0) {
      selectedFund.value = funds.value[0].code
    }
  } catch (error) {
    console.error('加载基金数据失败:', error)
  }
}

async function loadHistory() {
  if (!selectedFund.value) return
  try {
    const res = await getFundHistory(selectedFund.value, 90)
    historyData.value = res.data.data.history || []
  } catch (error) {
    console.error('加载历史数据失败:', error)
  }
}

watch(selectedFund, () => {
  loadHistory()
})

onMounted(() => {
  loadFunds()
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
.fund-selector {
  margin-bottom: 20px;
  text-align: center;
}
</style>
