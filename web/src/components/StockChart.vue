<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: {
    type: Array,
    default: () => []
  }
})

const chartRef = ref(null)
let chart = null

function initChart() {
  if (!chartRef.value || !props.data.length) return
  chart = echarts.init(chartRef.value)

  const dates = props.data.map(item => item.date.slice(5))
  const prices = props.data.map(item => item.close)

  const option = {
    title: {
      text: '价格走势',
      left: 'center',
      textStyle: { fontSize: 20 }
    },
    tooltip: {
      trigger: 'axis',
      formatter: function(params) {
        const p = params[0]
        return `${p.name}<br/>收盘价: ¥${p.value.toFixed(2)}`
      }
    },
    grid: {
      left: 60,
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
      scale: true,
      axisLabel: {
        fontSize: 14,
        formatter: '¥{value}'
      }
    },
    series: [{
      type: 'line',
      data: prices,
      smooth: true,
      symbol: 'circle',
      symbolSize: 6,
      lineStyle: { width: 2, color: '#00E676' },
      itemStyle: { color: '#00E676' },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(0, 230, 118, 0.3)' },
            { offset: 1, color: 'rgba(0, 230, 118, 0.05)' }
          ]
        }
      }
    }]
  }
  chart.setOption(option)
}

function resizeChart() {
  chart && chart.resize()
}

onMounted(() => {
  initChart()
  window.addEventListener('resize', resizeChart)
})

onUnmounted(() => {
  window.removeEventListener('resize', resizeChart)
  chart && chart.dispose()
})

watch(() => props.data, () => {
  if (chart && props.data.length) {
    const dates = props.data.map(item => item.date.slice(5))
    const prices = props.data.map(item => item.close)
    chart.setOption({
      xAxis: { data: dates },
      series: [{ data: prices }]
    })
  }
}, { deep: true })
</script>

<style scoped>
.chart-container {
  width: 100%;
  height: 400px;
}
</style>
