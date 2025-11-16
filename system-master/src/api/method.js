import axios from 'axios'

const api = axios.create({
  baseURL: '/api/dataset/method',
  timeout: 10000
})

api.interceptors.response.use(res => res.data, err => Promise.reject(err))

/* ----- 处理方法 ----- */
export const getMethodPage = (params) => api.get('/page', { params })
export const addMethod = (data)   => api.post('/add', data)

// 获取树形结构：method →  children[method_version]
export const getMethodTree = () => api.get('/tree')

// 根据 method_version.id 获取脚本文件内容
export const getScriptContent = (mvId) => api.get(`/script/${mvId}`)