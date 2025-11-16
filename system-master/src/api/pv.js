import axios from 'axios'

const api = axios.create({ baseURL: '/api/dataset/pv', timeout: 10000 })
api.interceptors.response.use(res => res.data, err => Promise.reject(err))

export const getVersionPage = (params) => api.get('/page', { params })
export const getVersionDetail = (id) => api.get(`/detail/${id}`)

export const getRelatedDatasets = (processedId) => api.get(`/related/${processedId}`)

export const saveAsDataset = (data) => api.post('/createDataset', data)

// 运行处理流水线
export const runProcess = (data) => api.post('/run', data)