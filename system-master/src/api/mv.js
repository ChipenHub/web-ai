import axios from 'axios'

const api = axios.create({
  baseURL: '/api/dataset/mv',
  timeout: 10000
})

api.interceptors.response.use(res => res.data, err => Promise.reject(err))

export const getVersionPage = (params) => api.get('/page', { params })
export const togglePublish = (data) => api.post('/publish', data)
export const getVersionDetail = (id) => api.get(`/detail/${id}`)
export const downloadScript = (path) => api.get(`/download`, { params: { path }, responseType: 'blob' })
export const createVersion = (data) => api.post('/create', data)

// 获取当前方法下的全部版本（不分页）
export const getAllVersions = (methodId) =>
  api.get('/all', { params: { methodId } })

export const getVersionScriptContent = (id) =>
  api.get(`/content/${id}`)   // 直接返回字符串