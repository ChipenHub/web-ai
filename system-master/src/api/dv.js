import axios from 'axios'

const api = axios.create({
  baseURL: '/api/dataset/dv',
  timeout: 10000
})

// 统一拦截：只返回业务数据
api.interceptors.response.use(
  res => res.data,
  err => Promise.reject(err)
)

/* ========== 数据集版本相关 ========== */

// 分页 + 筛选
export const getVersionPage = (params) => api.get('/page', { params })

// 发布 / 取消发布（单接口）
// 调用时传入 { id, publish: true } 或 { id, publish: false }
export const togglePublish = (data) => api.post('/publish', data)

// 批量销毁
export const batchDestroy = (data) => api.post('/batch/destroy', data)

// 查看详情
export const getVersionDetail = (id) => api.get(`/detail/${id}`)

// 下载数据文件（blob）
export const downloadDataFile = (path) => api.get(`/download`, { params: { path }, responseType: 'blob' })
    
export const getUndestroyTree = () => api.get('/tree')