import axios from 'axios';

// 这里填你的后端地址
const API_BASE_URL = 'http://127.0.0.1:5000/api';

// 创建 Axios 实例
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
});

export default api;
