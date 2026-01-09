<template>
  <div class="history-container">
    <!-- 顶部导航栏 -->
<!-- 顶部操作区 -->
<div class="history-nav">
  <div class="nav-right">
    <el-input
      v-model="searchQuery"
      placeholder="搜索文件名..."
      prefix-icon="el-icon-search"
      clearable
      style="width: 240px; margin-right: 12px"
      @clear="onSearchClear"
      @keyup.enter.native="onSearch"
    />
    <el-button type="primary" icon="el-icon-search" @click="onSearch">
      查询
    </el-button>
    <el-button type="default" icon="el-icon-refresh" @click="loadHistory">
      刷新
    </el-button>
  </div>
</div>


    <!-- 主内容区 -->
    <div class="history-content">
      <el-card shadow="never" class="history-card">
        <el-table
          v-loading="loading"
          :data="historyList"
          stripe
          style="width: 100%"
          empty-text="暂无历史记录"
          @sort-change="onSortChange"
        >
          <el-table-column
            prop="filename"
            label="文件名"
            min-width="180"
            sortable="custom"
          >
            <template #default="{ row }">
              <div class="file-cell">
                <i class="el-icon-document file-icon"></i>
                <span class="file-name">{{ row.filename }}</span>
              </div>
            </template>
          </el-table-column>

          <el-table-column
            prop="type"
            label="识别类型"
            width="140"
            sortable="custom"
          >
            <template #default="{ row }">
              <el-tag :type="getTagType(row.type)" effect="plain">
                {{ row.type }}
              </el-tag>
            </template>
          </el-table-column>

          <el-table-column prop="result" label="识别结果" min-width="200">
            <template #default="{ row }">
              <div class="result-cell">{{ truncateResult(row.result) }}</div>
            </template>
          </el-table-column>

          <el-table-column
            prop="date"
            label="识别日期"
            width="160"
            sortable="custom"
          >
            <template #default="{ row }">
              {{ formatDate(row.date) }}
            </template>
          </el-table-column>

          <el-table-column label="操作" width="180" fixed="right">
            <template #default="{ row }">
              <el-button size="small" type="text" icon="el-icon-view" @click="onView(row)">
                查看
              </el-button>
              <el-button
                size="small"
                type="text"
                icon="el-icon-delete"
                @click="onDelete(row)"
                style="color: #f56c6c"
              >
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <!-- 分页控件 -->
        <div class="pagination-wrapper">
          <el-pagination
            background
            layout="total, sizes, prev, pager, next, jumper"
            :total="total"
            :page-sizes="[10, 20, 50, 100]"
            :page-size="pageSize"
            :current-page="currentPage"
            @size-change="onPageSizeChange"
            @current-change="onPageChange"
          />
        </div>
      </el-card>
    </div>

    <!-- 查看详情对话框 -->
    <el-dialog
      v-model="detailVisible"
      :title="`记录详情 - ${currentItem?.filename || ''}`"
      width="60%"
    >
      <div v-if="currentItem" class="detail-content">
        <div class="detail-row">
          <span class="detail-label">识别类型：</span>
          <el-tag :type="getTagType(currentItem.type)" size="medium">
            {{ currentItem.type }}
          </el-tag>
        </div>
        <div class="detail-row">
          <span class="detail-label">识别时间：</span>
          <span>{{ formatDate(currentItem.date, true) }}</span>
        </div>
        <div class="detail-row">
          <span class="detail-label">完整结果：</span>
          <el-input
            type="textarea"
            :rows="6"
            :model-value="currentItem.result"
            readonly
            resize="none"
          />
        </div>
        <div v-if="currentItem.image" class="detail-row">
          <span class="detail-label">识别图片：</span>
          <el-image
            :src="currentItem.image"
            fit="contain"
            style="max-height: 300px"
          />
        </div>
      </div>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button type="primary" @click="onDownload(currentItem)">
          导出结果
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref } from 'vue'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

export default {
  name: 'HistoryView',
  setup() {
    const loading = ref(false)
    const historyList = ref([])
    const total = ref(0)
    const searchQuery = ref('')
    const currentPage = ref(1)
    const pageSize = ref(10)
    const sortProp = ref('date')
    const sortOrder = ref('descending')

    const currentItem = ref(null)
    const detailVisible = ref(false)

    const loadHistory = async () => {
  loading.value = true
  try {
    const token = localStorage.getItem('jwtToken') || localStorage.getItem('token') // ✅ 定义 token
    const apiSort = sortProp.value === 'date' ? 'timestamp' : sortProp.value
    const apiOrder = sortOrder.value === 'ascending' ? 'asc' : 'desc'

    const res = await axios.get('/api/history', {
      headers: {
        Authorization: `Bearer ${token}` // ✅ 使用 token
      },
      params: {
        page: currentPage.value,
        size: pageSize.value,
        search: searchQuery.value,
        sort: apiSort,
        order: apiOrder
      }
    })

    total.value = res.data.total
    historyList.value = res.data.items.map(item => ({
      id: item.id,
      filename: item.filename,
      type: item.action_type,
      result:
        typeof item.result === 'object'
          ? JSON.stringify(item.result, null, 2)
          : item.result,
      date: item.timestamp,
      image: item.image_url || null
    }))
  } catch (err) {
    console.error(err)
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}
    const formatDate = (iso, withTime = false) => {
      const d = new Date(iso)
      const Y = d.getFullYear()
      const M = String(d.getMonth() + 1).padStart(2, '0')
      const D = String(d.getDate()).padStart(2, '0')
      if (!withTime) return `${Y}-${M}-${D}`
      const hh = String(d.getHours()).padStart(2, '0')
      const mm = String(d.getMinutes()).padStart(2, '0')
      return `${Y}-${M}-${D} ${hh}:${mm}`
    }

    const getTagType = type => {
      const map = {
        '人脸检测': 'primary',
        '表情识别': 'success',
        '年龄性别': 'warning',
        '关键点提取': 'danger',
        '视频追踪': 'info'
      }
      return map[type] || 'info'
    }

    const truncateResult = txt => {
      return txt.length > 50 ? txt.slice(0, 50) + '...' : txt
    }

    // 事件处理
    const onSearch = () => {
      currentPage.value = 1
      loadHistory()
    }
    const onSearchClear = () => {
      searchQuery.value = ''
      onSearch()
    }
    const onPageChange = page => {
      currentPage.value = page
      loadHistory()
    }
    const onPageSizeChange = size => {
      pageSize.value = size
      currentPage.value = 1
      loadHistory()
    }
    const onSortChange = ({ prop, order }) => {
      sortProp.value = prop
      sortOrder.value = order
      loadHistory()
    }
    const onView = row => {
      currentItem.value = row
      detailVisible.value = true
    }
    const onDelete = row => {
  ElMessageBox.confirm(
    `确认删除 "${row.filename}" 吗？此操作不可恢复。`,
    '警告',
    { type: 'warning' }
  )
    .then(async () => {
      const token = localStorage.getItem('jwtToken') || localStorage.getItem('token')
      await axios.delete(`/api/history/${row.id}`, {
        headers: {
          Authorization: `Bearer ${token}`
        }
      })
      ElMessage.success('删除成功')
      loadHistory()
    })
    .catch(() => {})
}
 const onDownload = item => {
  const token = localStorage.getItem('jwtToken') || localStorage.getItem('token')
  const link = document.createElement('a')
  link.href = `/api/history/${item.id}/download`
  link.target = '_blank'
  link.rel = 'noopener'

  // 设置带 token 的请求头（通过 blob 下载）
  fetch(link.href, {
    method: 'GET',
    headers: {
      Authorization: `Bearer ${token}`
    }
  })
    .then(res => {
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      return res.blob()
    })
    .then(blob => {
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${item.filename || 'history'}_result.json`
      document.body.appendChild(a)
      a.click()
      a.remove()
      window.URL.revokeObjectURL(url)
    })
    .catch(err => {
      console.error(err)
      ElMessage.error('下载失败')
    })

  detailVisible.value = false
}
    // 初始加载
    loadHistory()

    return {
      loading,
      historyList,
      total,
      searchQuery,
      currentPage,
      pageSize,
      sortProp,
      sortOrder,
      currentItem,
      detailVisible,
      formatDate,
      getTagType,
      truncateResult,
      onSearch,
      onSearchClear,
      onPageChange,
      onPageSizeChange,
      onSortChange,
      onView,
      onDelete,
      onDownload
    }
  }
}
</script>

<style scoped lang="scss">
.history-container {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.nav-left {
  display: flex;
  align-items: center;
}
.nav-icon {
  font-size: 24px;
  color: #409eff;
  margin-right: 8px;
}
.nav-title {
  font-size: 18px;
  margin: 0;
}
.history-content {
  flex: 1;
  padding: 20px;
  background: #f5f7fa;
  display: flex;
  justify-content: center;
}
.history-card {
  border-radius: 8px;
  max-width: 1000px;
}
.file-cell {
  display: flex;
  align-items: center;
}
.file-icon {
  font-size: 18px;
  color: #409eff;
  margin-right: 6px;
}
.result-cell {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.pagination-wrapper {
  padding: 16px;
  text-align: right;
}
.detail-content .detail-row {
  display: flex;
  margin-bottom: 12px;
}
.detail-label {
  width: 100px;
  font-weight: 500;
  color: #606266;
}
.history-nav {
  display: flex;
  justify-content: flex-end;
  padding: 12px 24px 0;
  margin-top: 30px
}

.nav-right {
  display: flex;
  gap: 10px;
  align-items: center;
}

@media (max-width: 768px) {
  .nav-right {
    margin-top: 12px;
    width: 100%;
  }
}


</style>
