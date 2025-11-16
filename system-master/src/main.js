import { createApp } from 'vue'

import ElementPlus from 'element-plus';
import 'element-plus/dist/index.css'; // 核心样式
import App from './App.vue'
import router from './router/index';
import store from './store' 
// 暗色主题
import 'prismjs/themes/prism-tomorrow.css'
// 行号插件样式
import 'prismjs/plugins/line-numbers/prism-line-numbers.css'

import Prism from 'prismjs'
import 'prismjs/components/prism-python'   // Python 语法

const app = createApp(App)
app.use(router)
app.use(ElementPlus)
app.use(store)
app.mount('#app')
// 注册全局指令（同上）
app.directive('prism', {
  mounted(el) {
    el.classList.add('line-numbers')
    Prism.highlightAllUnder(el.parentElement)
  },
  updated(el) {
    Prism.highlightAllUnder(el.parentElement)
  }
})
