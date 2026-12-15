<script setup>
import { SITE } from '../config.js'

defineProps({
  theme: String,
  username: String,
  newUsername: { type: String, default: '' },
  activeSection: { type: String, default: 'top' },
})
defineEmits(['toggle-theme', 'refresh', 'apply-user'])
</script>

<template>
  <header class="nav">
    <a class="nav-logo" href="#top">
      <span class="logo-mark">{{ SITE.logoText }}</span>
      <span class="logo-name">
        {{ SITE.name }}
        <span class="logo-tag">{{ SITE.tagline }}</span>
      </span>
    </a>

    <nav class="nav-links">
      <a href="#top" :class="{ active: activeSection === 'top' }">首页</a>
      <a href="#projects" :class="{ active: activeSection === 'projects' }">项目</a>
      <a href="#activity" :class="{ active: activeSection === 'activity' }">动态</a>
    </nav>

    <div class="nav-right">
      <div class="user-switch">
        <input
          :value="newUsername"
          @input="$emit('update:newUsername', $event.target.value)"
          @keyup.enter="$emit('apply-user', newUsername)"
          placeholder="github 用户名"
          title="切换展示的用户"
        />
        <button class="btn primary" @click="$emit('apply-user', newUsername)">go</button>
      </div>
      <button class="btn" title="刷新数据" @click="$emit('refresh')">⟳</button>
      <button class="btn" :title="theme === 'dark' ? '亮色' : '暗色'" @click="$emit('toggle-theme')">
        {{ theme === 'dark' ? '☀' : '☾' }}
      </button>
    </div>
  </header>
</template>