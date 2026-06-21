import axios from './index'

export function getHoldings(type) {
  const params = type ? { type } : {}
  return axios.get('/holdings', { params })
}

export function createHolding(data) {
  return axios.post('/holdings', data)
}

export function updateHolding(code, data) {
  return axios.put(`/holdings/${code}`, data)
}

export function deleteHolding(code) {
  return axios.delete(`/holdings/${code}`)
}
