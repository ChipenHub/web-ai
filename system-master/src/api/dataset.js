import axios from 'axios'

const api = axios.create({
  baseURL: '/api/dataset',
  timeout: 10000
})

/* 1. 把业务数据直接抛给调用方 */
api.interceptors.response.use(
  response => response.data,   // 只返回 {code,data,msg}
  error => Promise.reject(error)
)

/* 2. 接口导出 */
export const addDataset = (formData) => api.post('/upload', formData)
export const getDatasetPage = (params) => api.get('/list', { params })
export const destroyDataset = (id) => api.post(`/destroy/${id}`)