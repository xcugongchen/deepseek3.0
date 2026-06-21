import axios from './index'

export function getStocks() {
  return axios.get('/stocks')
}

export function getStockQuote(code) {
  return axios.get(`/stocks/${code}/quote`)
}

export function getStockHistory(code, days = 90) {
  return axios.get(`/stocks/${code}/history`, { params: { days } })
}
