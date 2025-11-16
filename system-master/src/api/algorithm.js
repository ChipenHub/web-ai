// src/api/algorithm.js
import axios from 'axios'

const API_BASE_URL = 'http://127.0.0.1:5000/api' // 根据后端实际地址调整

export const algorithmAPI = {
  // 创建算法
  createAlgorithm(data) {
    return axios.post(`${API_BASE_URL}/algorithms`, data)
  },

  // 获取算法列表
  getAlgorithms(query = {}) {
    return axios.get(`${API_BASE_URL}/algorithms`, { params: query })
  },

  // 获取单个算法详情
  getAlgorithmById(id) {
    return axios.get(`${API_BASE_URL}/algorithms/${id}`)
  },

  // 创建算法版本
  createAlgorithmVersion(algorithmId, data) {
    return axios.post(`${API_BASE_URL}/algorithms/${algorithmId}/versions`, data)
  },

  // 获取算法版本列表
  getAlgorithmVersions(algorithmId, query = {}) {
    return axios.get(`${API_BASE_URL}/algorithms/${algorithmId}/versions`, { params: query })
  },

  // 获取算法版本详情
  getAlgorithmVersionById(algorithmId, versionId) {
    return axios.get(`${API_BASE_URL}/algorithms/${algorithmId}/versions/${versionId}`)
  },

  // 获取版本详情（别名方法，用于兼容现有代码）
  getVersionDetail(algorithmId, versionId) {
    return axios.get(`${API_BASE_URL}/algorithms/${algorithmId}/versions/${versionId}`)
  },

  // 更新算法版本
  updateAlgorithmVersion(algorithmId, versionId, data) {
    return axios.put(`${API_BASE_URL}/algorithms/${algorithmId}/versions/${versionId}`, data)
  },

  // 另存为算法版本
  saveAsAlgorithmVersion(algorithmId, versionId, data) {
    return axios.post(`${API_BASE_URL}/algorithms/${algorithmId}/versions/${versionId}/save-as`, data)
  },

  // 删除算法
  deleteAlgorithm(id) {
    return axios.delete(`${API_BASE_URL}/algorithms/${id}`)
  },

  // 获取分类列表
  getCategories() {
    return axios.get(`${API_BASE_URL}/algorithms/categories`)
  },

  // 删除算法版本
  deleteAlgorithmVersion(algorithmId, versionId) {
    return axios.delete(`${API_BASE_URL}/algorithms/${algorithmId}/versions/${versionId}`)
  },

  // 获取所有标签
  getTags() {
    return axios.get(`${API_BASE_URL}/tags`)
  }
}