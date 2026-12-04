<script setup lang="ts">
import { RouterLink } from 'vue-router'
</script>

<template>
  <div class="page">
    <section class="card center">
      <p class="eyebrow">404</p>
      <h1 class="page-title">这一页还不存在</h1>
      <p class="muted">地址可能输错了，或者这个功能还没有交付。</p>
      <RouterLink to="/" class="btn btn-primary">回到首页</RouterLink>
    </section>
  </div>
</template>
