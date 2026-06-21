import axios from './index'

export function getFunds() {
  return axios.get('/funds')
}

export function getFundNav(code) {
  return axios.get(`/funds/${code}/nav`)
}

export function getFundHistory(code, days = 90) {
  return axios.get(`/funds/${code}/history?days=${days}`)
}
