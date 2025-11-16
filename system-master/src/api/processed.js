import axios from 'axios'

const api = axios.create({
  baseURL: '/api/dataset/processed',
  timeout: 10000
})
api.interceptors.response.use(res => res.data, err => Promise.reject(err))

export const getPage = (params) => api.get('/page', { params })
export const createProcessed = (data) => api.post('/create', data)

export const getProcessedById = (id) => api.get(`/get/${id}`)