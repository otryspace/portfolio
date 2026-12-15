<script setup>
import { SITE } from '../config.js'

defineProps({ username: String })
</script>

<template>
  <footer class="site-footer">
    <div class="footer-inner">
      <a class="nav-logo" href="#top">
        <span class="logo-mark">{{ SITE.logoText }}</span>
        <span class="logo-name">{{ SITE.name }}</span>
      </a>
      <p class="footer-note">
        © {{ new Date().getFullYear() }} {{ SITE.name }} ·
        项目与动态数据来自 <a href="https://docs.github.com/rest" target="_blank" rel="noopener">GitHub API</a>
        （@{{ username }}）· cache 10min
      </p>
      <p class="footer-built">
        designed &amp; built by <span class="grad-text">{{ SITE.name }}</span>
        · <span class="dim">loosely coded with vue + vite</span>
      </p>
      <p class="footer-status">
        <span class="online-dot"></span>
        all systems nominal · <span class="blink">▮</span>
      </p>
    </div>
  </footer>
</template>