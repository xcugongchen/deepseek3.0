<template>
  <div class="returns-page">
    <h1 class="page-title">收益明细</h1>

    <el-row :gutter="20" class="summary-row">
      <el-col :span="4" v-for="(item, index) in summaryCards" :key="index">
        <el-card class="summary-card" :body-style="{ padding: '16px' }">
          <div class="summary-label">{{ item.label }}</div>
          <div class="summary-value" :class="getValueClass(item.value)">
            {{ item.value > 0 ? '+' : '' }}{{ item.value.toLocaleString() }}
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card class="chart-card">
      <template #header>
        <div class="chart-header">
          <span>日收益柱状图</span>
          <el-radio-group v-model="days" size="small" @change="loadData">
            <el-radio-button :label="7">7天</el-radio-button>
            <el-radio-button :label="30">30天</el-radio-button>
            <el-radio-button :label="60">60天</el-radio-button>
            <el-radio-button :label="90">90天</el-radio-button>
          </el-radio-group>
        </div>
      </template>
      <div ref="barRef" class="bar-chart"></div>
    </el-card>

    <el-card class="chart-card">
      <template #header>
        <span>累计收益趋势</span>
      </template>
      <div ref="cumulativeRef" class="line-chart"></div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import * as echarts from 'echarts'
import { getDailyReturns } from '../api/portfolio'

const dailyReturns = ref([])
const summary = ref({})
const days = ref(30)
const barRef = ref(null)
const cumulativeRef = ref(null)
let barChart = null
let cumulativeChart = null

const summaryCards = computed(() => [
  { label: '最大日收益', value: summary.value.maxDailyReturn || 0 },
  { label: '最小日收益', value: summary.value.minDailyReturn || 0 },
  { label: '平均日收益', value: summary.value.avgDailyReturn || 0 },
  { label: '上涨天数', value: summary.value.positiveDays || 0 },
  { label: '下跌天数', value: summary.value.negativeDays || 0 }
])

function getValueClass(value) {
  if (value > 0) return 'up'
  if (value < 0) return 'down'
  return ''
}

function initBarChart() {
  if (!barRef.value || !dailyReturns.value.length) return
  barChart = echarts.init(barRef.value)

  const data = [...dailyReturns.value].reverse()
  const dates = data.map(item => item.date.slice(5))
  const values = data.map(item => item.totalReturn)

  const option = {
    title: {
      text: '每日收益',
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
      left: 80,
      right: 40,
      top: 60,
      bottom: 40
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
      type: 'bar',
      data: values,
      barWidth: 60,
      itemStyle: {
        color: function(params) {
          return params.value >= 0 ? '#f5222d' : '#52c41a'
        }
      },
      label: {
        show: true,
        position: 'top',
        fontSize: 18,
        fontWeight: 'bold',
        formatter: function(params) {
          const sign = params.value >= 0 ? '+' : '-'
          return `${sign}¥${Math.abs(params.value).toFixed(0)}`
        }
      }
    }]
  }
  barChart.setOption(option)
}

function initCumulativeChart() {
  if (!cumulativeRef.value || !dailyReturns.value.length) return
  cumulativeChart = echarts.init(cumulativeRef.value)

  const data = [...dailyReturns.value].reverse()
  const dates = data.map(item => item.date.slice(5))
  let cumulative = 0
  const cumulativeValues = data.map(item => {
    cumulative += item.totalReturn
    return cumulative
  })

  const option = {
    title: {
      text: '累计收益趋势',
      left: 'center',
      textStyle: { fontSize: 20 }
    },
    tooltip: {
      trigger: 'axis',
      formatter: function(params) {
        const p = params[0]
        const sign = p.value >= 0 ? '+' : '-'
        return `${p.name}<br/>累计收益: ${sign}¥${Math.abs(p.value).toFixed(2)}`
      }
    },
    grid: {
      left: 80,
      right: 40,
      top: 60,
      bottom: 40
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
      data: cumulativeValues,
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
  cumulativeChart.setOption(option)
}

async function loadData() {
  try {
    const res = await getDailyReturns(days.value)
    const data = res.data.data
    dailyReturns.value = data.dailyReturns || []
    summary.value = data.summary || {}
    initBarChart()
    initCumulativeChart()
  } catch (error) {
    console.error('加载收益数据失败:', error)
  }
}

function resizeCharts() {
  barChart && barChart.resize()
  cumulativeChart && cumulativeChart.resize()
}

onMounted(() => {
  loadData()
  window.addEventListener('resize', resizeCharts)
})

onUnmounted(() => {
  window.removeEventListener('resize', resizeCharts)
  barChart && barChart.dispose()
  cumulativeChart && cumulativeChart.dispose()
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
.summary-card {
  text-align: center;
}
.summary-label {
  font-size: 12px;
  color: #888;
  margin-bottom: 8px;
}
.summary-value {
  font-size: 20px;
  font-weight: bold;
}
.up {
  color: #f5222d;
}
.down {
  color: #52c41a;
}
.chart-card {
  margin-bottom: 20px;
}
.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.bar-chart {
  width: 100%;
  height: 500px;
}
.line-chart {
  width: 100%;
  height: 400px;
}
</style>
