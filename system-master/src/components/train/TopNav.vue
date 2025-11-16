<template>
  <el-menu
    mode="horizontal"
    class="top-nav"
    :background-color="backgroundColor"
    :text-color="textColor"
    :active-text-color="textColor"
    :popper-offset="0"
    router
  >
    <!-- 左侧导航项 -->
    <el-menu-item 
      v-for="(item, index) in leftItems" 
      :key="index" 
      :index="item.path"
      :class="{ 'custom-active': isActive(item.path) }"
    >
      {{ item.label }}
    </el-menu-item>
    
    <!-- 弹性占位元素实现左右布局 -->
    <div style="flex-grow: 1"></div>
    
    <!-- 右侧导航项 -->
    <el-menu-item 
      v-for="(item, index) in rightItems" 
      :key="index" 
      :index="item.path"
    >
      {{ item.label }}
    </el-menu-item>
  </el-menu>
</template>

<script setup>
import { ref, computed } from 'vue';
import { useRoute } from 'vue-router';

// 保留原始样式变量
const backgroundColor = ref('#111010');
const textColor = ref('#fff');

// 获取当前路由信息
const route = useRoute();

// 左侧菜单项配置（与路由关联）
const leftItems = ref([
  { label: '数据', path: '/dataset' },
  { label: '处理方法', path: '/method' },
  { label: '数据处理', path: '/processed' },
  { label: '算法', path: '/algorithm' },
  { label: '训练过程', path: '/experiments' },
  { label: '模型', path: '/model' },
]);

// 右侧菜单项配置
const rightItems = ref([
  { label: '用户', path: '/user' },  // 预留路由
  { label: '设置', path: '/settings' }  // 预留路由
]);

// 计算当前激活的菜单项
const isActive = computed(() => (path) => {
  // 精确匹配路由路径
  return route.path === path;
});
</script>

<style scoped>
/* 核心布局样式（保留原始效果） */
.top-nav {
  padding: 12px 28px;
  display: flex;
  align-items: center;
  position: sticky;
  top: 0;
  z-index: 10;
  box-shadow: 0 4px 16px rgba(0,0,0,.1);
}

/* 覆盖Element默认样式以匹配设计 */
:deep(.el-menu--horizontal) {
  border-bottom: none !important;
  height: auto;
}
:deep(.el-menu--horizontal > .el-menu-item) {
  height: auto;
  line-height: normal;
  padding: 6px 10px;
  border-radius: 8px;
  transition: 0.2s;
  opacity: 0.95;
  margin: 0 4px;
  white-space: nowrap;
}
:deep(.el-menu--horizontal > .el-menu-item:hover) {
  background: rgba(255,255,255,.12) !important;
}

/* 自定义激活状态（完美复刻原始样式） */
:deep(.el-menu-item.custom-active),
:deep(.el-menu-item.is-active) {
  font-weight: 600;
  background: rgba(255,255,255,.18) !important;
  box-shadow: inset 0 0 0 1px rgba(255,255,255,.2);
}
</style>
