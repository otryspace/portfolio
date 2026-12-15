<script setup>
import { SITE } from '../config.js'

defineProps({ username: String })
</script>

<template>
  <footer class="wrap">
    <span>© {{ new Date().getFullYear() }} {{ SITE.name }}</span>
    <a :href="'https://github.com/' + username" target="_blank" rel="noopener">GitHub / @{{ username }} ↗</a>
  </footer>
</template>
