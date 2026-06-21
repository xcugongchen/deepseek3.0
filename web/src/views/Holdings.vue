<template>
  <div class="holdings-page">
    <h1 class="page-title">持仓管理</h1>

    <!-- 操作栏 -->
    <div class="toolbar">
      <el-radio-group v-model="filterType" size="default">
        <el-radio-button label="">全部</el-radio-button>
        <el-radio-button label="fund">基金</el-radio-button>
        <el-radio-button label="stock">股票</el-radio-button>
      </el-radio-group>
      <el-button type="primary" @click="openAddDialog">
        <el-icon><Plus /></el-icon>
        新增持仓
      </el-button>
    </div>

    <!-- 持仓表格 -->
    <el-card>
      <el-table :data="filteredHoldings" stripe style="width: 100%">
        <el-table-column prop="code" label="代码" width="100" />
        <el-table-column prop="name" label="名称" width="150" />
        <el-table-column prop="type" label="类型" width="80">
          <template #default="{ row }">
            <el-tag :type="row.type === 'fund' ? 'primary' : 'success'" size="small">
              {{ row.type === 'fund' ? '基金' : '股票' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="shares" label="份额/股数" width="120">
          <template #default="{ row }">
            {{ row.shares?.toFixed(2) || '0.00' }}
          </template>
        </el-table-column>
        <el-table-column prop="costNav" label="成本价" width="100">
          <template #default="{ row }">
            {{ row.costNav?.toFixed(4) || '0.0000' }}
          </template>
        </el-table-column>
        <el-table-column prop="totalCost" label="总成本" width="120">
          <template #default="{ row }">
            ¥{{ row.totalCost?.toFixed(2) || '0.00' }}
          </template>
        </el-table-column>
        <el-table-column prop="category" label="分类" width="120" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="openEditDialog(row)">
              编辑
            </el-button>
            <el-button type="danger" link size="small" @click="handleDelete(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑持仓' : '新增持仓'"
      width="500px"
      destroy-on-close
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="100px"
      >
        <el-form-item label="代码" prop="code">
          <el-input
            v-model="formData.code"
            placeholder="请输入6位代码"
            :disabled="isEdit"
            maxlength="6"
          />
        </el-form-item>
        <el-form-item label="名称" prop="name">
          <el-input v-model="formData.name" placeholder="请输入名称" />
        </el-form-item>
        <el-form-item label="类型" prop="type">
          <el-select v-model="formData.type" placeholder="请选择类型" style="width: 100%">
            <el-option label="基金" value="fund" />
            <el-option label="股票" value="stock" />
          </el-select>
        </el-form-item>
        <el-form-item label="份额/股数" prop="shares">
          <el-input-number
            v-model="formData.shares"
            :min="0"
            :precision="2"
            :step="100"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="成本价" prop="costNav">
          <el-input-number
            v-model="formData.costNav"
            :min="0"
            :precision="4"
            :step="0.01"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="总成本" prop="totalCost">
          <el-input-number
            v-model="formData.totalCost"
            :min="0"
            :precision="2"
            :step="100"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="分类" prop="category">
          <el-input v-model="formData.category" placeholder="可选分类标签" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { getHoldings, createHolding, updateHolding, deleteHolding } from '../api/holdings'

const holdings = ref([])
const filterType = ref('')
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const formRef = ref(null)

const formData = ref({
  code: '',
  name: '',
  type: 'fund',
  shares: 0,
  costNav: 0,
  totalCost: 0,
  category: ''
})

const formRules = {
  code: [
    { required: true, message: '请输入代码', trigger: 'blur' },
    { len: 6, message: '代码必须为6位', trigger: 'blur' }
  ],
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  type: [{ required: true, message: '请选择类型', trigger: 'change' }]
}

const filteredHoldings = computed(() => {
  if (!filterType.value) return holdings.value
  return holdings.value.filter(h => h.type === filterType.value)
})

async function loadHoldings() {
  try {
    const res = await getHoldings()
    holdings.value = res.data.data || []
  } catch (error) {
    ElMessage.error('加载持仓数据失败: ' + error.message)
  }
}

function openAddDialog() {
  isEdit.value = false
  formData.value = {
    code: '',
    name: '',
    type: 'fund',
    shares: 0,
    costNav: 0,
    totalCost: 0,
    category: ''
  }
  dialogVisible.value = true
}

function openEditDialog(row) {
  isEdit.value = true
  formData.value = { ...row }
  dialogVisible.value = true
}

async function handleSubmit() {
  try {
    await formRef.value.validate()
  } catch {
    return
  }

  submitting.value = true
  try {
    const data = {
      code: formData.value.code,
      name: formData.value.name,
      type: formData.value.type,
      shares: formData.value.shares,
      costNav: formData.value.costNav,
      totalCost: formData.value.totalCost,
      category: formData.value.category || null
    }

    if (isEdit.value) {
      await updateHolding(formData.value.code, data)
      ElMessage.success('更新成功')
    } else {
      await createHolding(data)
      ElMessage.success('新增成功')
    }

    dialogVisible.value = false
    loadHoldings()
  } catch (error) {
    ElMessage.error((isEdit.value ? '更新' : '新增') + '失败: ' + error.message)
  } finally {
    submitting.value = false
  }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(
      `确定要删除 ${row.name}(${row.code}) 吗？`,
      '确认删除',
      { type: 'warning' }
    )

    await deleteHolding(row.code)
    ElMessage.success('删除成功')
    loadHoldings()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败: ' + error.message)
    }
  }
}

onMounted(() => {
  loadHoldings()
})
</script>

<style scoped>
.page-title {
  font-size: 24px;
  margin-bottom: 20px;
}
.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
</style>
