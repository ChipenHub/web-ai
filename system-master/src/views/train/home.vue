<script setup>
import { ref } from 'vue';
import api from '../../api'; // 你的 axios 实例

const responseData = ref('');
const loading = ref(false);
const error = ref('');

// 测试后端接口函数
const testApi = async () => {
  loading.value = true;
  error.value = '';
  responseData.value = '';
  try {
    const res = await api.get('/users');
    responseData.value = JSON.stringify(res.data, null, 2);
  } catch (err) {
    error.value = err.message || '请求失败';
  } finally {
    loading.value = false;
  }
};
</script>

<template>
  <div id="app">
    <router-view /> <!-- 页面渲染位置 -->
    <button @click="testApi" :disabled="loading">
      {{ loading ? '请求中...' : '测试 Pipeline API' }}
    </button>

    <div v-if="error" style="color: red; margin-top: 10px;">
      错误: {{ error }}
    </div>

    <pre v-if="responseData" style="background:#f5f5f5; padding:10px; margin-top:10px;">
{{ responseData }}
    </pre>
  </div>
</template>

<style scoped>
button {
  padding: 8px 16px;
  cursor: pointer;
}
button:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}
</style>
