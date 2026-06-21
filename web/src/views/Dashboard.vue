<template>
  <div class="dashboard">
    <h1 class="page-title">投资组合总览</h1>
    <div class="update-time">更新时间: {{ overview.updateTime || '-' }}</div>

    <el-row :gutter="20" class="card-row">
      <el-col :span="6">
        <ReturnCard label="总资产" :value="overview.totalMarketValue" />
      </el-col>
      <el-col :span="6">
        <ReturnCard label="总成本" :value="-overview.totalCost" />
      </el-col>
      <el-col :span="6">
        <ReturnCard label="累计收益" :value="overview.totalReturn" :rate="overview.totalReturnRate" />
      </el-col>
      <el-col :span="6">
        <ReturnCard label="今日收益" :value="overview.todayReturn" :rate="overview.todayReturnRate" />
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card>
          <PortfolioPie :data="pieData" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <div ref="trendRef" class="trend-chart"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="detail-row">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>基金概览</span>
          </template>
          <div class="detail-item">
            <span>市值</span>
            <span class="value">{{ formatCurrencyNoSign(overview.fundValue) }}</span>
          </div>
          <div class="detail-item">
            <span>占比</span>
            <span class="value">{{ formatPercent(overview.fundRatio) }}</span>
          </div>
          <div class="detail-item">
            <span>收益</span>
            <span :class="getReturnClass(overview.fundReturn)">{{ formatCurrency(overview.fundReturn) }}</span>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>股票概览</span>
          </template>
          <div class="detail-item">
            <span>市值</span>
            <span class="value">{{ formatCurrencyNoSign(overview.stockValue) }}</span>
          </div>
          <div class="detail-item">
            <span>占比</span>
            <span class="value">{{ formatPercent(overview.stockRatio) }}</span>
          </div>
          <div class="detail-item">
            <span>收益</span>
            <span :class="getReturnClass(overview.stockReturn)">{{ formatCurrency(overview.stockReturn) }}</span>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import * as echarts from 'echarts'
import ReturnCard from '../components/ReturnCard.vue'
import PortfolioPie from '../components/PortfolioPie.vue'
import { getPortfolioOverview, getDailyReturns } from '../api/portfolio'
import { formatCurrency, formatCurrencyNoSign, formatPercent } from '../utils/format'

const overview = ref({})
const dailyReturns = ref([])
const trendRef = ref(null)
let trendChart = null

const pieData = computed(() => {
  return [
    { value: overview.value.fundValue || 0, name: '基金', itemStyle: { color: '#2979FF' } },
    { value: overview.value.stockValue || 0, name: '股票', itemStyle: { color: '#00E676' } }
  ]
})

function getReturnClass(value) {
  if (value > 0) return 'up'
  if (value < 0) return 'down'
  return ''
}

function initTrendChart() {
  if (!trendRef.value || !dailyReturns.value.length) return
  trendChart = echarts.init(trendRef.value)

  const dates = dailyReturns.value.map(item => item.date.slice(5)).reverse()
  const totalReturns = dailyReturns.value.map(item => item.totalReturn).reverse()

  const option = {
    title: {
      text: '收益趋势',
      left: 'center',
      textStyle: { fontSize: 20 }
    },
    tooltip: {
      trigger: 'axis',
      formatter: function(params) {
        const p = params[0]
        const sign = p.value >= 0 ? '+' : '-'
        return `${p.name}<br/>日收益: ${sign}¥${Math.abs(p.value).toFixed(2)}`
      }
    },
    grid: {
      left: 60,
      right: 20,
      top: 50,
      bottom: 30
    },
    xAxis: {
      type: 'category',
      data: dates,
      axisLabel: { fontSize: 14 }
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        fontSize: 14,
        formatter: function(v) {
          return (v >= 0 ? '+' : '-') + '¥' + Math.abs(v).toFixed(0)
        }
      }
    },
    series: [{
      type: 'line',
      data: totalReturns,
      smooth: true,
      symbol: 'circle',
      symbolSize: 6,
      lineStyle: { width: 2 },
      itemStyle: { color: '#2979FF' },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(41, 121, 255, 0.3)' },
            { offset: 1, color: 'rgba(41, 121, 255, 0.05)' }
          ]
        }
      }
    }]
  }
  trendChart.setOption(option)
}

async function loadData() {
  try {
    const [overviewRes, returnsRes] = await Promise.all([
      getPortfolioOverview(),
      getDailyReturns(30)
    ])
    overview.value = overviewRes.data.data
    dailyReturns.value = returnsRes.data.data.dailyReturns || []
    initTrendChart()
  } catch (error) {
    console.error('加载数据失败:', error)
  }
}

function resizeChart() {
  trendChart && trendChart.resize()
}

onMounted(() => {
  loadData()
  window.addEventListener('resize', resizeChart)
})

onUnmounted(() => {
  window.removeEventListener('resize', resizeChart)
  trendChart && trendChart.dispose()
})
</script>

<style scoped>
.page-title {
  font-size: 24px;
  margin-bottom: 8px;
}
.update-time {
  color: #888;
  font-size: 14px;
  margin-bottom: 20px;
}
.card-row {
  margin-bottom: 20px;
}
.chart-row {
  margin-bottom: 20px;
}
.trend-chart {
  width: 100%;
  height: 400px;
}
.detail-row .el-card {
  height: 200px;
}
.detail-item {
  display: flex;
  justify-content: space-between;
  padding: 12px 0;
  border-bottom: 1px solid #eee;
  font-size: 16px;
}
.detail-item:last-child {
  border-bottom: none;
}
.up {
  color: #f5222d;
  font-weight: bold;
}
.down {
  color: #52c41a;
  font-weight: bold;
}
</style>
