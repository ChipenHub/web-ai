<template>
  <div class="dataset-page">
    <TopNav />
    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/processed' }">数据处理</el-breadcrumb-item>
          <el-breadcrumb-item>处理记录</el-breadcrumb-item>
        </el-breadcrumb>

        <div slot="header" class="header-box"><span class="title">处理记录</span></div>

        <!-- 查询 -->
        <div class="query-container">
          <el-form :inline="true" :model="queryForm" size="medium">
            <el-form-item label="名称">
              <el-input v-model="queryForm.name" placeholder="请输入" clearable style="width:220px" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleQuery">查询</el-button>
              <el-button @click="handleReset">重置</el-button>
            </el-form-item>
          </el-form>
        </div>

        <!-- 新增 -->
        <div class="action-bar">
          <div class="action-buttons">
            <el-button type="primary" @click="openAddDialog">+ 新建</el-button>
          </div>
        </div>

        <!-- 表格 -->
        <el-table :data="paginatedData" stripe class="dataset-table">
          <el-table-column prop="p_name" label="处理记录名称" width="200" />
          <el-table-column prop="p_description" label="处理记录描述" show-overflow-tooltip />
          <el-table-column label="处理的数据集" width="280">
            <template #default="{ row }">
              <el-tag v-for="ds in row.dv_infos" :key="ds.dv_id" style="margin-right:4px">
                {{ ds.dv_name }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="create_time" label="创建时间" width="200" />
          <el-table-column label="操作" width="120">
            <template #default="{ row }">
              <div class="operation-buttons">
                <el-button type="text" size="small" @click="handleView(row)">查看</el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>

        <!-- 分页 -->
        <div class="pagination-container">
          <el-pagination
            v-model:current-page="pagination.current"
            v-model:page-size="pagination.pageSize"
            :total="pagination.total"
            :page-sizes="[5,10,20,50]"
            layout="total,sizes,prev,pager,next,jumper"
            background
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </div>

        <!-- 新增弹窗 -->
        <el-dialog title="新建处理记录" v-model="addVisible" width="600px">
          <el-form :model="addForm" ref="addFormRef" label-width="130px" :rules="addRules">
            <el-form-item label="处理记录名称" prop="p_name">
              <el-input v-model="addForm.p_name" placeholder="请输入名称" />
            </el-form-item>
            <el-form-item label="处理记录描述" prop="p_description">
              <el-input type="textarea" :rows="3" v-model="addForm.p_description" placeholder="请输入描述" />
            </el-form-item>
            <el-form-item label="处理的数据集" prop="dv_infos">
              <el-tree-select
                v-model="addForm.dv_infos"
                :data="datasetTree"
                multiple
                node-key="id"
                :props="{
                  label: (node) => node.d_name || node.name,
                  children: 'children',
                  disabled: (node) => node.children && node.children.length > 0   // 父节点禁用
                }"
                show-checkbox
                check-strictly
                placeholder="请选择数据集版本"
                style="width:100%"
              />
            </el-form-item>
          </el-form>
          <template #footer>
            <el-button @click="addVisible=false">取消</el-button>
            <el-button type="primary" @click="confirmAdd">确认</el-button>
          </template>
        </el-dialog>
      </el-card>
    </el-main>
  </div>
</template>

<script setup>
import { reactive, ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import TopNav from '@/components/train/TopNav.vue'
import { getPage, createProcessed } from '@/api/processed'
import { getUndestroyTree } from '@/api/dv'

const router = useRouter()

/* 查询 & 分页 */
const queryForm = reactive({ name: '' })
const pagination = reactive({ current: 1, pageSize: 5, total: 0 })
const paginatedData = ref([])

const loadTable = async () => {
  const res = await getPage({
    name: queryForm.name,
    current: pagination.current,
    pageSize: pagination.pageSize
  })
  paginatedData.value = res.records
  pagination.total = res.total
}

/* 新增弹窗 */
const addVisible = ref(false)
const addFormRef = ref()
const addForm = reactive({
  p_name: '',
  p_description: '',
  dv_infos: []
})
const addRules = {
  p_name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  p_description: [{ required: true, message: '请输入描述', trigger: 'blur' }],
  dv_infos: [{ type: 'array', required: true, min: 1, message: '至少选择一个数据集', trigger: 'change' }]
}
const datasetTree = ref([])   // 树形数据源

const openAddDialog = async () => {
  Object.assign(addForm, { p_name: '', p_description: '', dv_infos: [] })
  datasetTree.value = await getUndestroyTree()
  addVisible.value = true
}

const confirmAdd = () => {
  addFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    // 创建一个映射表，方便通过ID查找数据集信息（包含file_suffix）
    const dvMap = new Map()
    
    // 递归遍历树形结构，构建ID到数据集信息的映射（补充file_suffix）
    const buildDvMap = (nodes) => {
      nodes.forEach(node => {
        // 如果是叶子节点（数据集版本，有file_suffix字段），添加到映射表
        if (!node.children || node.children.length === 0) {
          dvMap.set(String(node.id), {
            dv_id: node.id,        // 数据集版本ID
            dv_name: node.name,    // 数据集版本名称
            file_suffix: node.file_suffix  // 新增：文件后缀字段
          })
        } else {
          // 如果有子节点，递归处理
          buildDvMap(node.children)
        }
      })
    }
    
    // 构建映射表（包含file_suffix）
    buildDvMap(datasetTree.value)
    
    // 将选中的ID转换为包含dv_id、dv_name、file_suffix的对象数组
    const selectedDvInfos = addForm.dv_infos.map(id => {
      return dvMap.get(String(id))
    }).filter(Boolean) // 过滤掉可能的无效项（若ID不存在）
    
    // 准备提交的数据（dv_infos已包含file_suffix）
    const payload = {
      ...addForm,
      dv_infos: selectedDvInfos, // 处理后的数据集信息（含文件后缀）
      create_by: 1,
      create_name: '颜暮凌'
    }
    
    try {
      const res = await createProcessed(payload)
      if (res.ok) {
        ElMessage.success('新增成功')
        addVisible.value = false
        loadTable()
      } else {
        ElMessage.error('新增失败')
      }
    } catch (error) {
      console.error('新增过程出错:', error)
      ElMessage.error('新增过程发生错误')
    }
  })
}

/* 查看 */
const handleView = (row) => {
  router.push({ path: '/pVersion', query: { p_id: row.id, p_name: row.p_name } })
}

/* 分页事件 */
const handleQuery = () => {
  pagination.current = 1;  // 重置到第一页
  loadTable();  // 重新加载表格数据
}

const handleReset = () => {
  queryForm.name = '';
  pagination.current = 1;
  loadTable();  // 重置后也需要重新加载数据
}
const handleSizeChange = (val) => {
  pagination.pageSize = val
  loadTable()
}
const handleCurrentChange = (val) => {
  pagination.current = val
  loadTable()
}

onMounted(async () => {
  loadTable()
  datasetTree.value = await getUndestroyTree() // 就是你上面贴的数据
})
</script>

<style scoped>
.dataset-page {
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
.query-container,
.action-bar {
  padding: 16px 20px;
  background-color: #fff;
  border-bottom: 1px solid #f0f0f0;
}
.query-form {
  display: flex;
  align-items: center;
}
.action-buttons {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}
.dataset-table {
  border-bottom: 1px solid #f0f0f0;
}
.operation-buttons {
  display: flex;
  margin-left: -10px;
}
.pagination-container {
  padding: 16px 20px;
  display: flex;
  justify-content: flex-end;
}
</style>