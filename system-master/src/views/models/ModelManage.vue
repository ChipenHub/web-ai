<template>
  <div class="model-manage">
    <!-- 顶部导航栏 -->
    <TopNav />
    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
    <!-- 面包屑 -->
    <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/model' }">模型</el-breadcrumb-item>
          <el-breadcrumb-item>模型管理</el-breadcrumb-item>
        </el-breadcrumb>

        <!-- 卡片头部标题区域 -->
        <div slot="header" class="header-box">
          <span class="title">模型管理</span>
        </div>

    <!-- 搜索筛选区域 -->
    <div class="query-container">
          <el-form :model="query" inline>
            <el-form-item label="名称">
              <el-input
                v-model="query.name"
                placeholder="请输入"
                style="width: 200px;"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="onQuery">查询</el-button>
              <el-button @click="onReset">重置</el-button>
            </el-form-item>
          </el-form>
        </div>


    <!-- 模型列表区域 -->
    <div class="model-list-section">
      <div class="section-header">
        <h3>模型列表</h3>
        <el-button type="primary" @click="onCreate">
          <!--<el-icon><Lightning /></el-icon>-->
          新建
        </el-button>
      </div>
      
      <el-table 
        :data="models" 
        style="width: 100%"
        v-loading="loading"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column prop="name" label="模型名称" min-width="120" />
        <el-table-column prop="description" label="模型描述" min-width="200" show-overflow-tooltip />
        <!-- <el-table-column prop="team" label="所属团队" width="150" /> -->
        <!-- <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column> -->
        <el-table-column prop="team" label="所属" width="150">
          <template #default="{ row }">
              {{ row.team }}  <!-- 直接显示 team 的值 -->
          </template>
        </el-table-column>
        <el-table-column prop="updated_at" label="更新时间" width="150">
          <template #default="{ row }">
            {{ formatDate(row.updated_at || row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="text" @click="onView(row)">
              <!--<el-icon><Lightning /></el-icon>-->
              查看
            </el-button>
            <el-button size="small" type="text" @click="onDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 分页区域 -->
    <div class="pagination-section">
      <div class="pagination-info">
        共{{ total }}条记录 第{{ currentPage }}/{{ Math.ceil(total / pageSize) }}页
      </div>
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="prev, pager, next"
        @current-change="onPageChange"
      />
      <div class="pagination-size">
        <el-select v-model="pageSize" @change="onPageSizeChange">
          <el-option label="10条/页" :value="10" />
          <el-option label="20条/页" :value="20" />
          <el-option label="50条/页" :value="50" />
        </el-select>
        <span class="jump-text">跳至</span>
        <el-input
          v-model="jumpPage"
          style="width: 60px; margin: 0 8px;"
          @keyup.enter="onJumpPage"
        />
        <span>页</span>
      </div>
    </div>
  </el-card>
</el-main>
    <!-- 新建模型弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      title="新建模型"
      width="600px"
      :before-close="handleDialogClose"
    >
      <el-form 
        :model="createForm" 
        :rules="createRules" 
        ref="createFormRef" 
        label-width="120px"
      >
        <el-form-item label="模型名称" prop="name">
          <el-input 
            v-model="createForm.name" 
            placeholder="请输入模型名称" 
            style="width: 400px;"
          />
        </el-form-item>
        <el-form-item label="模型描述" prop="description">
          <el-input
            v-model="createForm.description"
            type="textarea"
            :rows="4"
            placeholder="请输入模型描述"
            style="width: 400px;"
          />
        </el-form-item>
        <el-form-item label="所属类型" prop="ownerType">
          <el-radio-group 
            v-model="createForm.ownerType" 
            @change="handleOwnerTypeChange"
          >
            <el-radio label="personal">个人</el-radio>
            <el-radio label="team">团队</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item
          label="所属团队"
          prop="teamId"
          v-if="createForm.ownerType === 'team'"
        >
          <el-select 
            v-model="createForm.teamId" 
            placeholder="请选择团队" 
            clearable
          >
            <el-option
              v-for="team in teams"
              :key="team.id"
              :label="team.name"
              :value="team.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="模型文件" prop="model_file">
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :on-change="handleFileChange"
            :file-list="fileList"
            accept=".pkl"
            :limit="1"
            class="upload-area"
          >
            <el-button type="primary" size="large">选择 .pkl 文件</el-button>
            <template #tip>
              <div class="el-upload__tip">仅支持上传 .pkl 格式的模型文件</div>
            </template>
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button 
            type="primary" 
            :loading="createLoading" 
            @click="submitCreate"
          >
            创建模型
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
    import { ref, reactive, onMounted } from 'vue'
    import { useRouter } from 'vue-router'
    import { ElMessage, ElMessageBox } from 'element-plus'
    import { Lightning } from '@element-plus/icons-vue'
    import TopNav from '../../components/train/TopNav.vue'
    import { modelAPI } from '../../api/model'

    const router = useRouter()

    // 响应式数据（原有数据保持不变）
    const query = ref({ name: '' })
    const models = ref([])
    const currentPage = ref(1)
    const pageSize = ref(10)
    const total = ref(0)
    const loading = ref(false)
    const jumpPage = ref('')

    // 模拟数据（原有数据保持不变）
    const mockModels = [
      {
        id: 1,
        name: 'predict',
        description: '预测模型',
        team:'个人',
        created_at: '2025-09-04 10:45:00',
        updated_at: '2025-09-04 10:45:00'
      },
      {
        id: 2,
        name: 'Forecast',
        description: '预测模型',
        team:'个人',
        created_at: '2025-09-04 10:45:00',
        updated_at: '2025-09-04 10:45:00'
      }
    ]

    // 新建模型弹窗相关数据
    const dialogVisible = ref(false)
    const createLoading = ref(false)
    const createFormRef = ref(null)
    const uploadRef = ref(null)
    const fileList = ref([])

    const createForm = reactive({
      name: '',
      description: '',
      ownerType: 'personal',
      teamId: null,
      model_file: null
    })

    const teams = ref([
      { id: 't1', name: '团队1' },
      { id: 't2', name: '团队2' }
    ])

    // 新建模型表单验证规则
    const createRules = {
      name: [
        { required: true, message: '请输入模型名称', trigger: 'blur' },
        { min: 1, max: 50, message: '长度在 1 到 50 个字符', trigger: 'blur' }
      ],
      description: [
        { max: 500, message: '描述不能超过500个字符', trigger: 'blur' }
      ],
      ownerType: [
        { required: true, message: '请选择所属类型', trigger: 'change' }
      ],
      teamId: [
        {
          validator: (_, value, callback) => {
            if (createForm.ownerType === 'team' && !value) {
              callback(new Error('请选择所属团队'))
            } else {
              callback()
            }
          },
          trigger: 'change'
        }
      ],
      model_file: [
        { required: true, message: '请选择模型文件', trigger: 'change' }
      ]
    }

    // 处理文件变化
    const handleFileChange = (file) => {
      createForm.model_file = file.raw
      fileList.value = [file]
    }

    // 提交新建模型
    const submitCreate = async () => {
      if (!createFormRef.value) return
      try {
        await createFormRef.value.validate()
        createLoading.value = true

        const formData = new FormData()
        formData.append('name', createForm.name)
        formData.append('description', createForm.description)
        formData.append('model_file', createForm.model_file)
        formData.append('ownerType', createForm.ownerType)
        if (createForm.ownerType === 'team') {
          formData.append('teamId', createForm.teamId)
        }

        const res = await modelAPI.createModel(formData)
        if (res.data.status === 'success') {
          ElMessage.success('模型创建成功')
          dialogVisible.value = false
          fetchModels()
        } else {
          ElMessage.error('创建失败: ' + res.data.message)
        }
      } catch (error) {
        ElMessage.error('创建失败: ' + (error.response?.data?.message || error.message))
      } finally {
        createLoading.value = false
      }
    }

    // 处理所属类型变化
    const handleOwnerTypeChange = () => {
      if (createForm.ownerType === 'personal') {
        createForm.teamId = null
      }
    }

    // 处理弹窗关闭
    const handleDialogClose = () => {
      resetCreateForm()
      dialogVisible.value = false
    }

    // 重置新建模型表单
    const resetCreateForm = () => {
      createForm.name = ''
      createForm.description = ''
      createForm.ownerType = 'personal'
      createForm.teamId = null
      createForm.model_file = null
      fileList.value = []
      createFormRef.value?.resetFields()
    }

    // 获取模型列表（原有方法保持不变）
    const fetchModels = async () => {
      loading.value = true
      try {
        const response = await modelAPI.getModels(query.value)
        if (response.data.status === 'success') {
          let filteredData = response.data.data || []
          
          if (query.value.name) {
            filteredData = filteredData.filter(item => 
              item.name.toLowerCase().includes(query.value.name.toLowerCase())
            )
          }
          
          total.value = filteredData.length
          const start = (currentPage.value - 1) * pageSize.value
          const end = start + pageSize.value
          models.value = filteredData.slice(start, end)
          
          if (models.value.length === 0 && currentPage.value > 1) {
            currentPage.value = Math.ceil(total.value / pageSize.value)
            const newStart = (currentPage.value - 1) * pageSize.value
            const newEnd = newStart + pageSize.value
            models.value = filteredData.slice(newStart, newEnd)
          }
        } else {
          ElMessage.error('获取模型列表失败: ' + response.data.message)
        }
      } catch (error) {
        console.error('获取模型列表失败:', error)
        models.value = mockModels
        total.value = mockModels.length
        ElMessage.warning('使用模拟数据，API连接失败')
      } finally {
        loading.value = false
      }
    }

    // 查询（原有方法保持不变）
    const onQuery = () => {
      currentPage.value = 1
      fetchModels()
    }

    // 重置（原有方法保持不变）
    const onReset = () => {
      query.value.name = ''
      currentPage.value = 1
      fetchModels()
    }

    // 查看模型（原有方法保持不变）
    const onView = (row) => {
      router.push(`/models/${row.id}`)
    }

    // 删除模型（原有方法保持不变）
    const onDelete = async (row) => {
      try {
        await ElMessageBox.confirm(
          `确定要删除模型"${row.name}"吗？`,
          '确认删除',
          {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            type: 'warning',
          }
        )
        
        const response = await modelAPI.deleteModel(row.id)
        if (response.data.status === 'success') {
          ElMessage.success('删除成功')
          fetchModels()
        } else {
          ElMessage.error('删除失败: ' + response.data.message)
        }
      } catch (error) {
        if (error !== 'cancel') {
          console.error('删除失败:', error)
          ElMessage.error('删除失败: ' + (error.response?.data?.message || error.message))
        }
      }
    }

    // 新建模型（点击按钮显示弹窗）
    const onCreate = () => {
      dialogVisible.value = true
    }

    // 分页变化（原有方法保持不变）
    const onPageChange = (page) => {
      currentPage.value = page
      fetchModels()
    }

    // 每页条数变化（原有方法保持不变）
    const onPageSizeChange = (size) => {
      pageSize.value = size
      currentPage.value = 1
      fetchModels()
    }

    // 跳转页面（原有方法保持不变）
    const onJumpPage = () => {
      const page = parseInt(jumpPage.value)
      if (page && page > 0 && page <= Math.ceil(total.value / pageSize.value)) {
        currentPage.value = page
        fetchModels()
      } else {
        ElMessage.warning('请输入有效的页码')
      }
      jumpPage.value = ''
    }


    // 格式化日期（原有方法保持不变）
    const formatDate = (dateStr) => {
      if (!dateStr) return ''
      const date = new Date(dateStr)
      return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
      })
    }

    onMounted(() => {
      fetchModels()
    })
</script>

<style scoped>

.main-container {
  background-color: #f5f7fa;
  min-height: 100vh;
}

.main-container {
  padding: 20px;
}

.main-card {
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
}
.breadcrumb {
  padding: 10px 20px;
  border-bottom: 1px solid #f0f0f0;
}

.header-box {
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f0;
}

.title {
  font-size: 18px;
  font-weight: 600;
  color: #333;
}

.query-container {
  padding: 20px;
  background: #fff;
  border-bottom: 1px solid #f0f0f0;
}

.algorithm-list-section {
  background: #fff;
  border-radius: 4px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  margin-top: 0;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #ebeef5;
  background: #fff;
}
.section-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 500;
  color: #333;
}

.pagination-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: #fff;
  border-top: 1px solid #ebeef5;
}
.pagination-info {
  color: #666;
  font-size: 14px;
}
.pagination-size {
  display: flex;
  align-items: center;
  gap: 10px;
}
.jump-text {
  color: #666;
  font-size: 14px;
}

/* 表格 */
:deep(.el-table) {
  border: none;
}
:deep(.el-table th) {
  background-color: #fafafa;
  color: #333;
  font-weight: 500;
}
:deep(.el-table td) {
  border-bottom: 1px solid #ebeef5;
}

/* 按钮 */
:deep(.el-button--text) {
  padding: 0 8px;
}
</style>
