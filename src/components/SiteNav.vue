<script setup>
import { SITE } from '../config.js'

defineProps({
  theme: String,
  username: String,
  newUsername: { type: String, default: '' },
  activeSection: { type: String, default: 'top' },
  hasToken: Boolean,
  showToken: Boolean,
  tokenValue: { type: String, default: '' },
})
defineEmits(['toggle-theme', 'refresh', 'apply-user', 'toggle-token', 'update:tokenValue', 'save-token', 'open-palette'])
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
      <span class="online-pill" title="GitHub API 连接状态">
        <span class="online-dot"></span>online
      </span>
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
      <button
        class="btn kbd-btn"
        title="命令面板 (Ctrl+K)"
        @click="$emit('open-palette')"
      >⌘K</button>
      <button
        class="btn token-btn"
        :class="{ on: hasToken }"
        title="GitHub Token（解除 API 限流）"
        @click="$emit('toggle-token')"
      >🔑</button>
      <button class="btn" title="刷新数据" @click="$emit('refresh')">⟳</button>
      <button class="btn" :title="theme === 'dark' ? '亮色' : '暗色'" @click="$emit('toggle-theme')">
        {{ theme === 'dark' ? '☀' : '☾' }}
      </button>
    </div>
  </header>

  <!-- Token 输入条 -->
  <div v-if="showToken" class="token-bar">
    <div class="token-inner">
      <span class="token-label">🔑 github token</span>
      <input
        class="token-input"
        type="text"
        spellcheck="false"
        :value="tokenValue"
        @input="$emit('update:tokenValue', $event.target.value)"
        @keyup.enter="$emit('save-token')"
        placeholder="gho_… / ghp_… 留空清除 · 只存本机浏览器"
      />
      <button class="btn primary" @click="$emit('save-token')">保存</button>
      <a class="token-help" href="https://github.com/settings/tokens" target="_blank" rel="noopener">去生成 ↗</a>
    </div>
  </div>
</template>