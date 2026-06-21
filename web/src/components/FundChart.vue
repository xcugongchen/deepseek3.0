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
  const navs = props.data.map(item => item.nav)

  const option = {
    title: {
      text: '净值走势',
      left: 'center',
      textStyle: { fontSize: 20 }
    },
    tooltip: {
      trigger: 'axis',
      formatter: function(params) {
        const p = params[0]
        return `${p.name}<br/>净值: ${p.value.toFixed(4)}`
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
      axisLabel: { fontSize: 14 }
    },
    series: [{
      type: 'line',
      data: navs,
      smooth: true,
      symbol: 'circle',
      symbolSize: 6,
      lineStyle: { width: 2, color: '#2979FF' },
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
  if (chart) {
    const dates = props.data.map(item => item.date.slice(5))
    const navs = props.data.map(item => item.nav)
    chart.setOption({
      xAxis: { data: dates },
      series: [{ data: navs }]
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
