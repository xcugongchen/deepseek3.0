<template>
  <el-container class="app-container">
    <NavMenu />
    <el-main class="main-content">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import NavMenu from './components/NavMenu.vue'
</script>

<style>
.app-container {
  min-height: 100vh;
}
.main-content {
  padding: var(--spacing-lg);
  background: var(--bg-secondary);
}
</style>
