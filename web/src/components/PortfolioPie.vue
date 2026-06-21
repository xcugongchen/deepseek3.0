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
  const option = {
    title: {
      text: '资产分布',
      left: 'center',
      textStyle: { fontSize: 20 }
    },
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: 20,
      top: 'center'
    },
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['40%', '55%'],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 8,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: {
        show: true,
        fontSize: 14,
        formatter: '{b}\n{d}%'
      },
      labelLine: { show: true },
      data: props.data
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
    chart.setOption({ series: [{ data: props.data }] })
  }
}, { deep: true })
</script>

<style scoped>
.chart-container {
  width: 100%;
  height: 400px;
}
</style>
