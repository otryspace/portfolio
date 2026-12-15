<script setup>
import { SquareTerminal, Search, RefreshCw, Sun, Moon, X } from '@lucide/vue'
import { SITE } from '../config.js'

defineProps({
  theme: String,
  username: String,
  loading: Boolean,
  showToken: Boolean,
  tokenValue: { type: String, default: '' },
})
defineEmits(['toggle-theme', 'refresh', 'toggle-token', 'update:tokenValue', 'save-token', 'open-palette'])
</script>

<template>
  <header class="nav">
    <div class="wrap nav-inner">
      <a class="brand" href="#top"><SquareTerminal />{{ SITE.name }}</a>
      <nav>
        <a href="#projects">项目</a>
        <a href="#activity">动态</a>
      </nav>
      <button class="launcher" title="切换用户或执行命令" @click="$emit('open-palette')">
        <Search /><span>搜索用户或命令</span><kbd>Ctrl K</kbd>
      </button>
      <button title="刷新数据" :disabled="loading" @click="$emit('refresh')"><RefreshCw /></button>
      <button :title="theme === 'dark' ? '切换亮色' : '切换暗色'" @click="$emit('toggle-theme')">
        <Sun v-if="theme === 'dark'" /><Moon v-else />
      </button>
    </div>
  <!-- Token 输入条 -->
  <div v-if="showToken" class="token-bar">
    <div class="wrap token-inner">
      <span class="token-label">GitHub Token</span>
      <input
        class="token-input"
        type="password"
        spellcheck="false"
        :value="tokenValue"
        @input="$emit('update:tokenValue', $event.target.value)"
        @keyup.enter="$emit('save-token')"
        placeholder="gho_… / ghp_… 留空清除 · 只存本机浏览器"
      />
      <button :disabled="loading" class="btn primary" @click="$emit('save-token')">保存</button>
      <a class="token-help" href="https://github.com/settings/tokens" target="_blank" rel="noopener">去生成 ↗</a>
      <button title="关闭" @click="$emit('toggle-token')"><X /></button>
    </div>
  </div>
  </header>
</template>