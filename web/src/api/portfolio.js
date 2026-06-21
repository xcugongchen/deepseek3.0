import axios from './index'

export function getPortfolioOverview() {
  return axios.get('/portfolio/overview')
}

export function getDailyReturns(days = 30) {
  return axios.get(`/portfolio/daily-returns?days=${days}`)
}
