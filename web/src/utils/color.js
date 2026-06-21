/** 图表颜色配置 */

// 预定义颜色数组，用于图表系列
export const CHART_COLORS = [
  '#2979FF', // 蓝色
  '#00E676', // 绿色
  '#FF1744', // 红色
  '#FF3D00', // 深橙
  '#D500F9', // 紫色
  '#6DFFB8', // 青绿
]

/**
 * 获取图表颜色
 * @param {number} index - 系列索引
 * @returns {string} 颜色值
 */
export function getChartColor(index) {
  return CHART_COLORS[index % CHART_COLORS.length]
}

/**
 * 根据数值判断涨跌颜色
 * @param {number} value - 数值
 * @returns {string} 颜色值（正数红色，负数绿色）
 */
export function getReturnColor(value) {
  if (value > 0) return '#f5222d' // 红
  if (value < 0) return '#52c41a' // 绿
  return '#888' // 灰
}
