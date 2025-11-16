// src/api/model.js
import axios from 'axios'

const API_BASE_URL = 'http://127.0.0.1:5000/api' // 根据后端实际地址调整

export const modelAPI = {
  // 创建模型
  createModel(data) {
    return axios.post(`${API_BASE_URL}/models`, data)
  },

  // 获取模型列表
  getModels(query = {}) {
    return axios.get(`${API_BASE_URL}/models`, { params: query })
  },

  // 分析压缩包
  analyzeArchive(data) {
    return axios.post(`${API_BASE_URL}/models/analyze-archive`, data)
  },

  // 获取模型详情
  getModel(id) {
    return axios.get(`${API_BASE_URL}/models/${id}`)
  },

  // 更新模型
  updateModel(id, data) {
    return axios.put(`${API_BASE_URL}/models/${id}`, data)
  },

  // 删除模型
  deleteModel(id) {
    return axios.delete(`${API_BASE_URL}/models/${id}`)
  },

  // 发布模型
  publishModel(id) {
    return axios.post(`${API_BASE_URL}/models/${id}/publish`)
  },

  // 获取模型版本列表
  getModelVersions(modelId, query = {}) {
    return axios.get(`${API_BASE_URL}/models/${modelId}/versions`, { params: query })
  },

  // 获取模型版本详情
  getModelVersion(modelId, versionId) {
    return axios.get(`${API_BASE_URL}/models/${modelId}/versions/${versionId}`)
  },

  // 创建模型版本
  createModelVersion(modelId, data) {
    return axios.post(`${API_BASE_URL}/models/${modelId}/versions`, data)
  },

  // 更新模型版本
  updateModelVersion(modelId, versionId, data) {
    return axios.put(`${API_BASE_URL}/models/${modelId}/versions/${versionId}`, data)
  },

  // 删除模型版本
  deleteModelVersion(modelId, versionId) {
    return axios.delete(`${API_BASE_URL}/models/${modelId}/versions/${versionId}`)
  },

  // 下载模型文件
  downloadModelFile(modelId, versionId) {
    return axios.get(`${API_BASE_URL}/models/${modelId}/versions/${versionId}/download`, {
      responseType: 'blob'
    })
  },

  // 分析模型文件
  analyzeModelFile(formData) {
    return axios.post(`${API_BASE_URL}/models/analyze`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  // 获取算法脚本
  getAlgorithmScript(modelId, versionId) {
    return axios.get(`${API_BASE_URL}/models/${modelId}/versions/${versionId}/algorithm-script`)
  },

  // 获取数据字段
  getDataFields(modelId, versionId) {
    return axios.get(`${API_BASE_URL}/models/${modelId}/versions/${versionId}/data-fields`)
  },

  // 更新模型版本状态
  updateVersionStatus(modelId, versionId, status) {
    return axios.put(`${API_BASE_URL}/models/${modelId}/versions/${versionId}/status`, { status })
  },

  // 获取模型版本详情（别名方法，保持API一致性）
  getVersionDetail(modelId, versionId) {
    return axios.get(`${API_BASE_URL}/models/${modelId}/versions/${versionId}`)
  }
} 