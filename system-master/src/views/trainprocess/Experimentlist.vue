<template>
  <div class="experiments-page">
    <!-- 顶部黑色菜单栏 -->
    <TopNav />

    <!-- 主体内容 -->
    <el-main class="main-container">
      <el-card shadow="never" class="main-card">
        <!-- 面包屑 -->
        <el-breadcrumb separator="/" class="breadcrumb">
          <el-breadcrumb-item :to="{ path: '/experiments' }">实验</el-breadcrumb-item>
          <el-breadcrumb-item>实验管理</el-breadcrumb-item>
        </el-breadcrumb>

        <!-- 卡片头部标题区域 -->
        <div class="header-box">
          <span class="title">实验管理</span>
        </div>

        <!-- 查询区 -->
        <div class="query-container">
          <el-form :inline="true" :model="queryForm" size="medium" class="query-form">
            <el-form-item label="实验名称">
              <el-input
                v-model="queryForm.name"
                placeholder="请输入实验名称"
                clearable
                style="width: 220px"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleQuery">查询</el-button>
              <el-button @click="handleReset">重置</el-button>
            </el-form-item>
          </el-form>
        </div>

        <!-- 操作区 -->
        <div class="action-bar">
          <div class="action-buttons">
            <el-button type="primary" size="medium" @click="showCreateExp = true">+ 新建实验</el-button>
            <el-button size="medium" @click="fetchExperiments">刷新</el-button>
          </div>
        </div>

        <!-- 实验表格 -->
        <el-table
          :data="filteredExperiments"
          stripe
          style="width: 100%; margin-top: 16px"
          class="experiment-table"
        >
          <el-table-column type="selection" width="50" />
          <el-table-column prop="name" label="实验名" min-width="180" />
          <el-table-column prop="desc" label="实验描述" min-width="220" />
          <el-table-column prop="owner_type" label="归属类型" width="140" />
          <el-table-column prop="create_name" label="创建人" width="140" />
          <el-table-column prop="create_time" label="创建时间" width="180" />
          <el-table-column label="操作" width="160" align="left">
            <template #default="{ row }">
              <div class="operation-buttons">
                <el-button type="text" size="small" @click="goToVersions(row)">
                  查看详情
                </el-button>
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
            :page-sizes="[5, 10, 20, 50]"
            layout="total, sizes, prev, pager, next, jumper"
            background
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange"
          />
        </div>
      </el-card>
    </el-main>

    <!-- 新建实验弹窗 -->
    <el-dialog v-model="showCreateExp" title="新建实验" width="600px">
      <el-divider style="margin-top: 5px; padding-top: 10px;" />
      <el-form 
        :model="newExperiment" 
        ref="addFormRef" 
        label-width="120px"
        style="margin: 0 auto; width: 80%"
      >
        <el-form-item label="实验名称" prop="name">
          <el-input v-model="newExperiment.name" placeholder="请输入实验名称" />
        </el-form-item>
        <el-form-item label="实验描述" prop="desc">
          <el-input v-model="newExperiment.desc" placeholder="请输入实验描述" />
        </el-form-item>
        <el-form-item label="归属类型" prop="type">
          <el-input v-model="newExperiment.owner_type" placeholder="请输入归属类型" />
        </el-form-item>
        <!-- <el-form-item label="创建人" prop="owner">
          <el-input v-model="newExperiment.owner_id" placeholder="请输入创建人" />
        </el-form-item> -->
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showCreateExp = false">取消</el-button>
          <el-button type="primary" @click="createExperiment">确认</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from "vue";
import { useRouter } from "vue-router";
import api from "../../api";
import TopNav from "../../components/train/TopNav.vue";

const router = useRouter();

// 查询表单
const queryForm = reactive({
  name: ""
});

// 分页
const pagination = reactive({
  current: 1,
  pageSize: 5,
  total: 0
});

const showCreateExp = ref(false);
const newExperiment = ref({ name: "", desc: "", owner_type: "", owner_id: 1 });
const experiments = ref([]);

const fetchExperiments = async () => {
  try {
    const res = await api.get("/experiments/experiments/list", {
      params: {
        page: pagination.current,
        page_size: pagination.pageSize,
        query_name: queryForm.name || ""
      }
    });
    experiments.value = res.data.experiments.map(exp => ({
      id: exp.id,
      name: exp.experiment_name,
      desc: exp.description || "暂无描述",
      owner_type: exp.owner_type || "默认类型",
      owner_id: exp.owner_id || "未知",
      create_name: exp.create_name || "未知",
      create_by: exp.create_by || "未知",
      create_time: exp.create_time?.slice(0, 10) || "未知",
    }));

    pagination.total = res.data.total;
    
  } catch (err) {
    console.error("接口失败，使用假数据", err);
    experiments.value = [];
  } finally {
    // 不管成功失败都加一条假数据
    experiments.value.push({
      id: "exp001",
      name: "图像分类实验",
      desc: "用于猫狗识别的深度学习实验",
      owner_type: "个人",
      owner_id: "张三",
      create_time: "2025-09-02",
    });
    pagination.total = experiments.value.length;
  }
};


const filteredExperiments = computed(() => {
  if (!queryForm.name) return experiments.value;
  return experiments.value.filter(e => e.name.includes(queryForm.name));
});

const goToVersions = (exp) => {
  router.push({ 
    name: "ExperimentVersions", 
    params: { experimentId: exp.id },
    query: { experimentName: exp.name}
  });
};

const createExperiment = async () => {
  try {
    await api.post("/experiments/experiments/create", {
      experiment_name: newExperiment.value.name,
      description: newExperiment.value.desc,
      owner_type: newExperiment.value.owner_type,
      owner_id: newExperiment.value.owner_id,

    });
    showCreateExp.value = false;
    newExperiment.value = { name: "", desc: "", owner_type: "", owner_id: "" };
    await fetchExperiments();
  } catch (err) {
    console.error(err);
  }
};

// 查询
const handleQuery = async () => {
  pagination.current = 1;
  await fetchExperiments();
};

// 重置
const handleReset = () => {
  queryForm.name = "";
  pagination.current = 1;
  fetchExperiments();
};

// 分页大小变化
const handleSizeChange = (val) => {
  pagination.pageSize = val;
  fetchExperiments();
};

// 分页页码变化
const handleCurrentChange = (val) => {
  pagination.current = val;
  fetchExperiments();
};

onMounted(() => fetchExperiments());
</script>

<style scoped>
.experiments-page {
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
  background-color: #fff;
  border-bottom: 1px solid #f0f0f0;
}

.query-form {
  display: flex;
  align-items: center;
}

.action-bar {
  padding: 16px 20px;
  background-color: #fff;
  border-bottom: 1px solid #f0f0f0;
}

.action-buttons {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.experiment-table {
  margin: 0;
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
