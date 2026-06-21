<template>
  <el-aside width="200px" class="nav-menu">
    <div class="logo">投资组合</div>
    <el-menu
      :default-active="activeIndex"
      router
      class="menu"
    >
      <el-menu-item index="/dashboard">
        <el-icon><DataLine /></el-icon>
        <span>总览</span>
      </el-menu-item>
      <el-menu-item index="/funds">
        <el-icon><TrendCharts /></el-icon>
        <span>基金</span>
      </el-menu-item>
      <el-menu-item index="/stocks">
        <el-icon><Histogram /></el-icon>
        <span>股票</span>
      </el-menu-item>
      <el-menu-item index="/returns">
        <el-icon><Money /></el-icon>
        <span>收益</span>
      </el-menu-item>
        <el-menu-item index="/holdings">
          <el-icon><Setting /></el-icon>
          <span>持仓管理</span>
        </el-menu-item>
      </el-menu>
  </el-aside>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { DataLine, TrendCharts, Histogram, Money, Setting } from '@element-plus/icons-vue'

const route = useRoute()
const activeIndex = computed(() => route.path)
</script>

<style scoped>
.nav-menu {
  background: #1a1a2e;
  min-height: 100vh;
}
.logo {
  height: 60px;
  line-height: 60px;
  text-align: center;
  color: #fff;
  font-size: 18px;
  font-weight: bold;
  border-bottom: 1px solid #2a2a4e;
}
.menu {
  background: transparent;
  border-right: none;
}
:deep(.el-menu-item) {
  color: #a0a0c0;
}
:deep(.el-menu-item.is-active) {
  color: #fff;
  background: #2a2a4e;
}
:deep(.el-menu-item:hover) {
  background: #2a2a4e;
  color: #fff;
}
</style>
