export function formatCurrency(value) {
  if (value === null || value === undefined) return '-'
  const num = Number(value)
  const sign = num >= 0 ? '+' : '-'
  const abs = Math.abs(num)
  return `${sign}¥${abs.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

export function formatCurrencyNoSign(value) {
  if (value === null || value === undefined) return '-'
  const num = Number(value)
  return `¥${num.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

export function formatPercent(value) {
  if (value === null || value === undefined) return '-'
  const num = Number(value)
  const sign = num >= 0 ? '+' : '-'
  return `${sign}${Math.abs(num).toFixed(2)}%`
}

export function formatNumber(value, digits = 2) {
  if (value === null || value === undefined) return '-'
  return Number(value).toFixed(digits)
}

export function formatDate(dateStr) {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}月${date.getDate()}日`
}
