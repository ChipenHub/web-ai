<template>
  <div class="version-compare-container">

    <!-- 页面标题 -->
    <div class="page-title">
      <h2>版本对比</h2>
    </div>

    <!-- 版本选择区域 -->
    <div class="version-selection">
      <el-card class="selection-card">
        <template #header>
          <div class="card-header">
            <span>选择对比版本</span>
            <div class="header-actions">
              <span v-if="versionRows.filter(row => row.versionId).length > 0" class="selection-info">
                已选择 {{ versionRows.filter(row => row.versionId).length }} 个版本
              </span>
              <el-button type="primary" @click="addVersionRow" :disabled="versionRows.length >= 5">
                添加版本
              </el-button>
            </div>
          </div>
        </template>
        
        <div class="version-rows">
          <div v-for="(row, index) in versionRows" :key="index" class="version-row">
            <el-select 
              v-model="row.versionId" 
              placeholder="选择版本" 
              @change="onVersionChange(index)"
              style="width: 300px;"
            >
              <el-option
                v-for="version in availableVersions"
                :key="version.id"
                :label="`${version.version_name || '未命名'} (${version.id})`"
                :value="version.id"
              />
            </el-select>
            
            <el-button 
              type="danger" 
              size="small" 
              @click="removeVersionRow(index)"
              :disabled="versionRows.length <= 2"
              style="margin-left: 10px;"
            >
              删除
            </el-button>
          </div>
        </div>
        
        <div class="compare-actions">
          <el-button type="primary" @click="startCompare" :disabled="!canCompare">
            开始对比
          </el-button>
          <el-button @click="resetSelection">重置选择</el-button>
        </div>
      </el-card>
    </div>

    <!-- 对比结果区域 -->
    <div v-if="compareData.length > 0" class="compare-results">
      <!-- 对比表格 -->
      <el-card class="compare-table-card">
        <template #header>
          <div class="card-header">
            <span>对比表格</span>
          </div>
        </template>
        
        <el-table :data="compareTableData" border style="width: 100%">
          <el-table-column prop="metric" label="指标" width="150" />
          <el-table-column 
            v-for="version in compareData" 
            :key="version.id"
            :label="`${version.version_name || '未命名'} (${version.id})`"
            :prop="`version_${version.id}`"
          >
            <template #default="scope">
              <span v-if="scope.row.metric === 'Run ID'">{{ getSourceRunId(version) }}</span>
              <span v-else-if="scope.row.metric === 'Model Version'">{{ version.version_name || '未命名' }}</span>
              <span v-else-if="scope.row.metric === 'accuracy'">
                {{ formatAccuracy(version.accuracy_metrics) }}
              </span>
              <span v-else-if="scope.row.metric === 'features_used'">
                {{ getFeaturesUsed(version) }}
              </span>
              <span v-else>{{ scope.row[`version_${version.id}`] || '-' }}</span>
            </template>
          </el-table-column>
        </el-table>
      </el-card>

      <!-- 对比图表 -->
      <el-card class="compare-charts-card">
        <template #header>
          <div class="card-header">
            <span>对比图</span>
            <div class="chart-type-selector">
              <el-button 
                :type="chartType === 'bar' ? 'primary' : 'default'"
                @click="chartType = 'bar'"
              >
                柱状图
              </el-button>
              <el-button 
                :type="chartType === 'line' ? 'primary' : 'default'"
                @click="chartType = 'line'"
              >
                折线图
              </el-button>
            </div>
          </div>
        </template>
        
        <div class="charts-container">
          <div class="chart-wrapper">
            <div ref="accuracyChart" style="width: 100%; height: 400px;"></div>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 关闭按钮 -->
    <div class="close-button">
      <el-button @click="goBack">
        <i class="el-icon-close"></i>
        关闭
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, nextTick, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { modelAPI } from '../../api/model.js'
import * as echarts from 'echarts'

const route = useRoute()
const router = useRouter()

// 响应式数据
const modelId = ref(route.params.id)
const availableVersions = ref([])
const versionRows = reactive([
  { versionId: '' },
  { versionId: '' }
])
const compareData = ref([])
const chartType = ref('bar')
const accuracyChart = ref(null)

// 从URL参数初始化版本选择
const initVersionSelection = () => {
  const versionsParam = route.query.versions
  if (versionsParam) {
    const versionIds = versionsParam.split(',')
    // 清空现有选择
    versionRows.splice(0, versionRows.length)
    // 添加选中的版本
    versionIds.forEach(versionId => {
      versionRows.push({ versionId: versionId.trim() })
    })
    
    // 如果选择了版本，显示提示信息
    if (versionIds.length >= 2) {
      ElMessage.success(`已自动选择 ${versionIds.length} 个版本，点击"开始对比"即可进行对比`)
      
      // 自动获取版本数据并开始对比
      nextTick(() => {
        startCompare()
      })
    }
  }
}

// 计算属性
const canCompare = computed(() => {
  return versionRows.every(row => row.versionId) && 
         versionRows.length >= 2 &&
         new Set(versionRows.map(row => row.versionId)).size === versionRows.length
})

const compareTableData = computed(() => {
  const metrics = [
    { metric: 'Run ID' },
    { metric: 'Model Version' },
    { metric: 'accuracy' },
    { metric: 'features_used' }
  ]
  
  return metrics
})

// 方法
const fetchAvailableVersions = async () => {
  try {
    const response = await modelAPI.getModelVersions(modelId.value)
    if (response.data.status === 'success') {
      availableVersions.value = response.data.data || []
    }
  } catch (error) {
    console.error('获取版本列表失败:', error)
    ElMessage.error('获取版本列表失败')
  }
}

const addVersionRow = () => {
  if (versionRows.length < 5) {
    versionRows.push({ versionId: '' })
  }
}

const removeVersionRow = (index) => {
  if (versionRows.length > 2) {
    versionRows.splice(index, 1)
  }
}

const onVersionChange = (index) => {
  // 检查是否有重复选择
  const selectedIds = versionRows.map(row => row.versionId).filter(id => id)
  const uniqueIds = new Set(selectedIds)
  if (selectedIds.length !== uniqueIds.size) {
    ElMessage.warning('不能选择相同的版本进行对比')
    versionRows[index].versionId = ''
    return
  }
}

const resetSelection = () => {
  versionRows.splice(0, versionRows.length)
  versionRows.push({ versionId: '' }, { versionId: '' })
  compareData.value = []
}

const startCompare = async () => {
  if (!canCompare.value) {
    ElMessage.warning('请至少选择两个不同的版本进行对比')
    return
  }

  try {
    const selectedVersions = versionRows.filter(row => row.versionId)
    const versionPromises = selectedVersions.map(row => 
      modelAPI.getModelVersion(modelId.value, row.versionId)
    )
    
    const responses = await Promise.all(versionPromises)
    const versions = responses.map(response => {
      if (response.data.status === 'success') {
        return response.data.data
      }
      throw new Error('获取版本详情失败')
    })
    
    compareData.value = versions
    await nextTick()
    renderCharts()
    
    ElMessage.success('对比完成')
  } catch (error) {
    console.error('版本对比失败:', error)
    ElMessage.error('版本对比失败')
  }
}

const formatAccuracy = (metrics) => {
  if (!metrics) return '未知'
  
  if (typeof metrics === 'string') {
    try {
      const parsed = JSON.parse(metrics)
      if (parsed.accuracy !== undefined) {
        return parseFloat(parsed.accuracy).toFixed(6)
      }
      if (parsed.raw_content) {
        const parts = parsed.raw_content.split(' ')
        if (parts.length >= 2) {
          const value = parseFloat(parts[1])
          return !isNaN(value) ? value.toFixed(6) : '未知'
        }
      }
    } catch (e) {
      // 如果不是JSON，尝试直接解析数字
      const match = metrics.match(/(\d+\.?\d*)/)
      return match ? parseFloat(match[1]).toFixed(6) : metrics
    }
  }
  
  if (typeof metrics === 'object' && metrics.accuracy !== undefined) {
    return parseFloat(metrics.accuracy).toFixed(6)
  }
  
  return '未知'
}

const getSourceRunId = (version) => {
  console.log('🔍 检查版本数据:', version)
  
  // 尝试从meta_yaml中提取source_run_id
  if (version.meta_yaml) {
    console.log('📋 找到meta_yaml:', version.meta_yaml)
    try {
      const meta = JSON.parse(version.meta_yaml)
      console.log('✅ 解析meta_yaml成功:', meta)
      if (meta['source_run_id']) {
        console.log('🎯 找到source_run_id:', meta['source_run_id'])
        return meta['source_run_id']
      }
    } catch (e) {
      console.warn('❌ 解析meta_yaml失败:', e)
    }
  } else {
    console.log('⚠️ 没有找到meta_yaml字段')
  }
  
  // 如果都没有，使用版本ID作为备选
  if (version.id) {
    console.log('🔄 使用版本ID作为备选:', version.id)
    return version.id.toString()
  }
  return '未知'
}

const getFeaturesUsed = (version) => {
  // 从版本信息中提取特征信息
  if (version.features_used) return version.features_used
  if (version.version_name && version.version_name.includes('Features')) {
    const match = version.version_name.match(/Features[-\s](.+)/)
    return match ? match[1] : '未知'
  }
  return '未知'
}

const formatTime = (time) => {
  if (!time) return '未知'
  try {
    return new Date(time).toLocaleString('zh-CN')
  } catch (e) {
    return time
  }
}

const renderCharts = () => {
  if (!compareData.value.length) return
  
  // 渲染准确率图表
  renderAccuracyChart()
}

const renderAccuracyChart = () => {
  if (!accuracyChart.value) return
  
  const chart = echarts.init(accuracyChart.value)
  
  const xAxisData = compareData.value.map(v => v.version_name || `v${v.id}`)
  const accuracyData = compareData.value.map(v => {
    const accuracy = formatAccuracy(v.accuracy_metrics)
    return accuracy === '未知' ? 0 : parseFloat(accuracy)
  })
  
  // 创建渐变色
  const colors = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe']
  
  const option = {
    title: {
      text: '模型版本准确率对比',
      left: 'center',
      top: 20,
      textStyle: {
        fontSize: 18,
        fontWeight: 600,
        color: '#2c3e50'
      },
      subtext: `共 ${compareData.value.length} 个版本`,
      subtextStyle: {
        fontSize: 12,
        color: '#7f8c8d'
      }
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e1e8ed',
      borderWidth: 1,
      textStyle: {
        color: '#2c3e50'
      },
      formatter: function(params) {
        const data = params[0]
        const version = compareData.value[data.dataIndex]
        let tooltip = `<div style="padding: 8px 0;">
          <div style="font-weight: 600; margin-bottom: 8px; color: #2c3e50;">
            ${data.name}
          </div>
          <div style="margin-bottom: 4px;">
            <span style="color: #7f8c8d;">准确率:</span> 
            <span style="color: #e74c3c; font-weight: 600; font-size: 16px;">
              ${(data.value * 100).toFixed(2)}%
            </span>
          </div>`
        
        if (version.version_name) {
          tooltip += `<div style="margin-bottom: 4px;">
            <span style="color: #7f8c8d;">版本名称:</span> 
            <span style="color: #2c3e50;">${version.version_name}</span>
          </div>`
        }
        
        if (version.algorithm) {
          tooltip += `<div style="margin-bottom: 4px;">
            <span style="color: #7f8c8d;">算法:</span> 
            <span style="color: #2c3e50;">${version.algorithm}</span>
          </div>`
        }
        
        tooltip += `</div>`
        return tooltip
      }
    },
    grid: {
      left: '8%',
      right: '8%',
      top: '15%',
      bottom: '15%'
    },
    xAxis: {
      type: 'category',
      data: xAxisData,
      axisLine: {
        lineStyle: {
          color: '#bdc3c7'
        }
      },
      axisTick: {
        show: false
      },
      axisLabel: {
        color: '#7f8c8d',
        fontSize: 12,
        fontWeight: 500
      }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 1,
      interval: 0.2,
      axisLine: {
        show: false
      },
      axisTick: {
        show: false
      },
      axisLabel: {
        color: '#7f8c8d',
        fontSize: 12,
        formatter: function(value) {
          return (value * 100).toFixed(0) + '%'
        }
      },
      splitLine: {
        lineStyle: {
          color: '#ecf0f1',
          type: 'dashed'
        }
      }
    },
    series: [{
      name: '准确率',
      type: chartType.value,
      data: accuracyData,
      itemStyle: {
        color: function(params) {
          return colors[params.dataIndex % colors.length]
        },
        borderRadius: chartType.value === 'bar' ? [4, 4, 0, 0] : 0,
        shadowBlur: 10,
        shadowColor: 'rgba(0, 0, 0, 0.1)',
        shadowOffsetX: 0,
        shadowOffsetY: 2
      },
      barWidth: chartType.value === 'bar' ? '60%' : undefined,
      lineStyle: chartType.value === 'line' ? {
        width: 3,
        shadowBlur: 10,
        shadowColor: 'rgba(0, 0, 0, 0.1)'
      } : undefined,
      symbol: chartType.value === 'line' ? 'circle' : undefined,
      symbolSize: chartType.value === 'line' ? 8 : undefined,
      emphasis: {
        itemStyle: {
          shadowBlur: 20,
          shadowColor: 'rgba(0, 0, 0, 0.2)'
        }
      }
    }],
    animation: true,
    animationDuration: 1000,
    animationEasing: 'cubicOut'
  }
  
  chart.setOption(option)
}



const goBack = () => {
  router.push(`/models/${modelId.value}`)
}

// 监听图表类型变化
watch(chartType, () => {
  if (compareData.value.length > 0) {
    renderCharts()
  }
})

onMounted(() => {
  fetchAvailableVersions()
  initVersionSelection()
})
</script>

<style scoped>
.version-compare-container {
  background-color: #f5f7fa;
  min-height: 100vh;
  padding: 20px;
}

.page-title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-bottom: 20px;
}

.version-selection {
  background-color: #fff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
  padding: 20px;
}

.selection-card {
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
}

.selection-card .el-card__header {
  background: none;
  border-bottom: 1px solid #f0f0f0;
  padding: 16px 20px;
}

.selection-card .el-card__body {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 15px;
}

.selection-info {
  color: #67c23a;
  font-weight: 500;
  font-size: 14px;
}

.version-rows {
  margin-bottom: 20px;
}

.version-row {
  display: flex;
  align-items: center;
  margin-bottom: 15px;
}

.compare-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
}

.compare-results {
  margin-bottom: 30px;
}

.compare-table-card,
.compare-charts-card {
  background-color: #fff;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
  margin-bottom: 20px;
}

.compare-charts-card .el-card__header {
  background: none;
  border-bottom: 1px solid #f0f0f0;
  padding: 16px 20px;
}

.compare-charts-card .el-card__body {
  padding: 0;
}

.charts-container {
  display: flex;
  justify-content: center;
  max-width: 800px;
  margin: 0 auto;
  background: none;
  border-radius: 16px;
  padding: 30px;
  box-shadow: none;
  position: relative;
  overflow: hidden;
}

.chart-wrapper {
  background: none;
  border-radius: 12px;
  padding: 20px;
  box-shadow: none;
  width: 100%;
  min-height: 400px;
}

.chart-type-selector {
  display: flex;
  gap: 10px;
}

.chart-type-selector .el-button {
  border-radius: 20px;
  padding: 8px 20px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.chart-type-selector .el-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.chart-type-selector .el-button--primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

.chart-type-selector .el-button--default {
  background: white;
  border: 2px solid #e1e8ed;
  color: #7f8c8d;
}

.chart-type-selector .el-button--default:hover {
  border-color: #667eea;
  color: #667eea;
}

.close-button {
  text-align: center;
  margin-top: 30px;
}

@media (max-width: 768px) {
  .version-row {
    flex-direction: column;
    align-items: stretch;
  }

  .version-row .el-select {
    margin-bottom: 10px;
  }
}
</style>