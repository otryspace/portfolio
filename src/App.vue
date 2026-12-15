<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import RepoCard from './components/RepoCard.vue'
import ActivityFeed from './components/ActivityFeed.vue'
import ActivityHeatmap from './components/ActivityHeatmap.vue'
import CommandPalette from './components/CommandPalette.vue'
import SiteNav from './components/SiteNav.vue'
import SiteFooter from './components/SiteFooter.vue'
import { langColor } from './langColors.js'
import { DEFAULT_USERNAME, API_BASE, CACHE_MS, SITE } from './config.js'

/* ---------- 状态 ---------- */
const theme = ref(localStorage.getItem('gh-theme') || 'dark')
const username = ref(localStorage.getItem('gh-user') || DEFAULT_USERNAME)
const profile = ref(null)
const repos = ref([])
const events = ref([])
const loading = ref(false)
const error = ref('')
const search = ref('')
const sortBy = ref('updated') // stars | forks | updated | name
const langFilter = ref('all')
const newUsername = ref('')

watch(theme, (t) => {
  document.documentElement.setAttribute('data-theme', t)
  localStorage.setItem('gh-theme', t)
})

/* ---------- 数据获取 ---------- */
const cacheKey = (u) => `gh-cache:${u}`

// GitHub token（可选）：存在浏览器 localStorage，限额 60 → 5000 次/小时
const token = ref(localStorage.getItem('gh-token') || '')
const tokenInput = ref(token.value)
const showTokenBox = ref(false)

function applyToken() {
  saveToken(tokenInput.value)
  showTokenBox.value = false
  loadData(username.value, true)
}

function saveToken(t) {
  token.value = t.trim()
  if (token.value) localStorage.setItem('gh-token', token.value)
  else localStorage.removeItem('gh-token')
}

function readCache(u, allowStale = false) {
  try {
    const raw = localStorage.getItem(cacheKey(u))
    if (!raw) return null
    const data = JSON.parse(raw)
    if (!allowStale && Date.now() - data.ts > CACHE_MS) return null
    return data
  } catch { return null }
}

async function ghFetch(path) {
  const headers = { Accept: 'application/vnd.github+json' }
  if (token.value) headers.Authorization = `Bearer ${token.value}`
  const res = await fetch(API_BASE + path, { headers })
  if (!res.ok) throw new Error(`GitHub API 返回 ${res.status}`)
  return res.json()
}

async function loadData(u, force = false) {
  error.value = ''
  if (!force) {
    const cached = readCache(u)
    if (cached) {
      profile.value = cached.profile
      repos.value = cached.repos
      events.value = cached.events || []
      loading.value = false
      return
    }
  }
  loading.value = true
  try {
    const enc = encodeURIComponent(u)
    const p = ghFetch(`/users/${enc}`)
    const r1 = ghFetch(`/users/${enc}/repos?per_page=100&page=1&sort=pushed`)
    const ev = ghFetch(`/users/${enc}/events/public?per_page=60`).catch(() => [])
    const [prof, firstPage, evts] = await Promise.all([p, r1, ev])
    let all = firstPage
    if (firstPage.length === 100) {
      const rest = await ghFetch(`/users/${enc}/repos?per_page=100&page=2&sort=pushed`)
      all = all.concat(rest)
    }
    profile.value = prof
    repos.value = all
    events.value = evts
    localStorage.setItem(cacheKey(u), JSON.stringify({ ts: Date.now(), profile: prof, repos: all, events: evts }))
  } catch (e) {
    // 403 限流 / 断网时回退到旧缓存，不白屏
    const stale = readCache(u, true)
    if (stale && !e.message.includes('404')) {
      profile.value = stale.profile
      repos.value = stale.repos
      events.value = stale.events || []
      const ageMin = Math.round((Date.now() - stale.ts) / 60000)
      error.value = `GitHub API ${e.message.includes('403') ? '限流（403）' : '暂不可用'}，显示 ${ageMin} 分钟前的缓存`
    } else {
      error.value = e.message.includes('404')
        ? `用户「${u}」不存在，或没有公开仓库`
        : `加载失败：${e.message}`
    }
  } finally {
    loading.value = false
  }
}

function applyUser(u) {
  const name = String(u).trim()
  if (!name) return
  username.value = name
  localStorage.setItem('gh-user', name)
  loadData(name, true)
}

onMounted(() => {
  document.documentElement.setAttribute('data-theme', theme.value)
  newUsername.value = username.value
  loadData(username.value)
  scrambleTo(SITE.heroTitle[1])
  window.addEventListener('keydown', onGlobalKey)
})

/* ---------- ⌘K 命令面板 ---------- */
const paletteOpen = ref(false)

function onGlobalKey(e) {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault()
    paletteOpen.value = !paletteOpen.value
  }
}

function gotoSection(id) {
  document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' })
}

/* ---------- 派生数据 ---------- */
const totalStars = computed(() => repos.value.reduce((s, r) => s + r.stargazers_count, 0))
const totalForks = computed(() => repos.value.reduce((s, r) => s + r.forks_count, 0))

const joinedYear = computed(() =>
  profile.value?.created_at ? new Date(profile.value.created_at).getFullYear() : null
)

const aboutItems = computed(() => {
  if (!profile.value) return []
  const p = profile.value
  const items = []
  if (joinedYear.value) items.push({ icon: '◷', text: `since ${joinedYear.value}` })
  if (p.location) items.push({ icon: '⌖', text: p.location })
  if (p.company) items.push({ icon: '❖', text: p.company.replace(/^@/, '') })
  if (p.blog) {
    const host = p.blog.replace(/^https?:\/\//, '').replace(/\/$/, '')
    items.push({ icon: '✦', text: host, link: p.blog.match(/^https?:/) ? p.blog : `https://${p.blog}` })
  }
  return items
})

const languages = computed(() => {
  const map = new Map()
  for (const r of repos.value) {
    if (r.language) map.set(r.language, (map.get(r.language) || 0) + 1)
  }
  return [...map.entries()].sort((a, b) => b[1] - a[1])
})

// 语言分布条（按仓库数占比）
const langBars = computed(() => {
  const total = languages.value.reduce((s, [, n]) => s + n, 0)
  if (!total) return []
  return languages.value.map(([lang, count]) => ({
    lang,
    count,
    pct: Math.round((count / total) * 100),
    color: langColor(lang),
  }))
})

/* ---------- 滚动高亮当前分区（scroll spy） ---------- */
const activeSection = ref('top')
let observer = null

onMounted(() => {
  const targets = ['top', 'projects', 'activity']
    .map((id) => document.getElementById(id))
    .filter(Boolean)
  observer = new IntersectionObserver(
    (entries) => {
      for (const en of entries) {
        if (en.isIntersecting) activeSection.value = en.target.id
      }
    },
    { rootMargin: '-30% 0px -60% 0px' }
  )
  targets.forEach((t) => observer.observe(t))
})

const filteredRepos = computed(() => {
  let list = repos.value
  const q = search.value.trim().toLowerCase()
  if (q) {
    list = list.filter(
      (r) =>
        r.name.toLowerCase().includes(q) ||
        (r.description || '').toLowerCase().includes(q)
    )
  }
  if (langFilter.value !== 'all') {
    list = list.filter((r) => r.language === langFilter.value)
  }
  const sorters = {
    stars: (a, b) => b.stargazers_count - a.stargazers_count,
    forks: (a, b) => b.forks_count - a.forks_count,
    name: (a, b) => a.name.localeCompare(b.name),
    updated: (a, b) => new Date(b.pushed_at) - new Date(a.pushed_at),
  }
  return [...list].sort(sorters[sortBy.value])
})

/* ---------- 科幻层：标题解码动画 ---------- */
const SCRAMBLE_CHARS = '!<>-_/[]{}=+*^?#01'
const decodedTitle = ref(SITE.heroTitle[1])
let scrambleTimer = null

function scrambleTo(text) {
  clearInterval(scrambleTimer)
  const total = 26
  let frame = 0
  scrambleTimer = setInterval(() => {
    frame++
    const progress = frame / total
    decodedTitle.value = text
      .split('')
      .map((c, i) => {
        if (c === ' ' || i / text.length < progress - 0.15) return c
        return SCRAMBLE_CHARS[Math.floor(Math.random() * SCRAMBLE_CHARS.length)]
      })
      .join('')
    if (frame >= total) {
      decodedTitle.value = text
      clearInterval(scrambleTimer)
    }
  }, 45)
}

/* ---------- 科幻层：数字滚动 ---------- */
const shownNums = reactive({ repos: 0, stars: 0, forks: 0, followers: 0 })

function countTo(key, target) {
  if (target == null) return
  const from = shownNums[key]
  if (from === target) return
  const start = performance.now()
  const dur = 900
  function step(now) {
    const t = Math.min(1, (now - start) / dur)
    const eased = 1 - Math.pow(1 - t, 3)
    shownNums[key] = Math.round(from + (target - from) * eased)
    if (t < 1) requestAnimationFrame(step)
  }
  requestAnimationFrame(step)
}

watch(
  [() => repos.value.length, totalStars, totalForks, () => profile.value?.followers],
  ([r, s, f, fl]) => {
    countTo('repos', r)
    countTo('stars', s)
    countTo('forks', f)
    countTo('followers', fl ?? 0)
  },
  { immediate: true }
)
</script>

<template>
  <div id="top">
    <!-- ============ 导航 ============ -->
    <SiteNav
      :theme="theme"
      :username="username"
      :active-section="activeSection"
      :has-token="!!token"
      :show-token="showTokenBox"
      v-model:token-value="tokenInput"
      v-model:new-username="newUsername"
      @toggle-theme="theme = theme === 'dark' ? 'light' : 'dark'"
      @refresh="loadData(username, true)"
      @apply-user="applyUser($event)"
      @toggle-token="showTokenBox = !showTokenBox"
      @save-token="applyToken"
      @open-palette="paletteOpen = true"
    />

    <!-- ============ Hero 首屏 ============ -->
    <section class="hero">
      <div class="hero-deco deco-1"></div>
      <div class="hero-deco deco-2"></div>
      <div class="hero-deco deco-3"></div>

      <div class="hero-inner">
        <img
          v-if="profile"
          class="hero-avatar"
          :src="profile.avatar_url"
          :alt="profile.login"
        />
        <div v-else class="hero-avatar skeleton"></div>

        <div class="hero-text">
          <div class="hero-kicker"><span class="kicker-line"></span>{{ SITE.tagline }}</div>
          <h1 class="hero-title">
            <span class="hero-title-pre">{{ SITE.heroTitle[0] }}</span>
            <span class="grad-text">{{ decodedTitle }}</span>
          </h1>
          <p class="hero-sub">{{ profile?.bio || SITE.heroSubtitle }}</p>

          <div v-if="aboutItems.length" class="hero-meta">
            <template v-for="(it, i) in aboutItems" :key="i">
              <span class="meta-sep" v-if="i">·</span>
              <a v-if="it.link" class="meta-item" :href="it.link" target="_blank" rel="noopener">
                <span class="meta-icon">{{ it.icon }}</span>{{ it.text }}
              </a>
              <span v-else class="meta-item"><span class="meta-icon">{{ it.icon }}</span>{{ it.text }}</span>
            </template>
          </div>

          <div class="hero-actions">
            <a class="btn primary big" href="#projects">查看项目 ↓</a>
            <a
              class="btn big"
              :href="profile?.html_url || `https://github.com/${username}`"
              target="_blank" rel="noopener"
            >GitHub ↗</a>
          </div>
        </div>
      </div>

      <div class="hero-stats">
        <div class="hstat">
          <div class="hnum">{{ shownNums.repos }}</div>
          <div class="hlabel">repositories</div>
        </div>
        <div class="hstat">
          <div class="hnum"><span class="star-mark">★</span>{{ shownNums.stars }}</div>
          <div class="hlabel">stars earned</div>
        </div>
        <div class="hstat">
          <div class="hnum">{{ shownNums.forks }}</div>
          <div class="hlabel">forks</div>
        </div>
        <div class="hstat">
          <div class="hnum">{{ profile ? shownNums.followers : '—' }}</div>
          <div class="hlabel">followers</div>
        </div>
      </div>
    </section>

    <div v-if="error" class="wrap error-banner">✗ {{ error }}</div>

    <!-- ============ 项目 ============ -->
    <div class="label-row" id="projects">
      <span class="section-num">01</span>
      <span class="section-label">projects</span>
      <span class="label-rule"></span>
      <span class="label-count">{{ filteredRepos.length }}/{{ repos.length }}</span>
    </div>

    <!-- 语言分布条 -->
    <section v-if="langBars.length" class="langbar-section wrap">
      <div class="langbar" :aria-label="'语言分布'">
        <span
          v-for="lb in langBars"
          :key="lb.lang"
          class="langbar-seg"
          :style="{ width: lb.pct + '%', background: lb.color }"
          :title="`${lb.lang} · ${lb.count} 个仓库`"
        ></span>
      </div>
      <div class="langbar-legend">
        <span v-for="lb in langBars.slice(0, 5)" :key="lb.lang" class="legend-item">
          <span class="dot" :style="{ background: lb.color }"></span>{{ lb.lang }}
          <b>{{ lb.pct }}%</b>
        </span>
      </div>
    </section>

    <section v-if="repos.length" class="toolbar wrap">
      <label class="search-wrap">
        <span class="prompt">❯</span>
        <input class="search" v-model="search" placeholder="搜索项目…" />
      </label>
      <select v-model="langFilter">
        <option value="all">全部语言</option>
        <option v-for="[lang, n] in languages" :key="lang" :value="lang">
          {{ lang }} ({{ n }})
        </option>
      </select>
      <select v-model="sortBy">
        <option value="updated">最近更新</option>
        <option value="stars">最多 Star</option>
        <option value="forks">最多 Fork</option>
        <option value="name">按名称</option>
      </select>
    </section>

    <main class="grid wrap">
      <div v-if="loading" class="empty">
        <div class="glyph">$ fetch --all</div>
        <div class="title">正在加载…</div>
      </div>
      <template v-else>
        <RepoCard v-for="(repo, i) in filteredRepos" :key="repo.id" :repo="repo" :index="i" />
        <div v-if="!filteredRepos.length && !repos.length" class="empty wide">
          <div class="glyph">$ ls projects</div>
          <div class="title">empty directory</div>
          <p>还没有公开仓库 —— 创建后点导航栏 ⟳ 即可看到。</p>
        </div>
        <div v-else-if="!filteredRepos.length" class="empty wide">
          <div class="glyph">$ grep '{{ search }}'</div>
          <div class="title">no matches</div>
          <p>试试换个关键词或语言筛选。</p>
        </div>
      </template>
    </main>

    <!-- ============ 动态 ============ -->
    <div class="label-row" id="activity">
      <span class="section-num">02</span>
      <span class="section-label">activity</span>
      <span class="label-rule"></span>
      <span class="label-count">最近 90 天</span>
    </div>
    <section class="wrap activity-section">
      <ActivityHeatmap :events="events" />
      <ActivityFeed :events="events" :loading="loading" :username="username" />
    </section>

    <!-- ============ 页脚 ============ -->
    <SiteFooter :username="username" />

    <!-- ============ ⌘K 命令面板 ============ -->
    <CommandPalette
      :open="paletteOpen"
      :username="username"
      @close="paletteOpen = false"
      @goto="gotoSection($event)"
      @toggle-theme="theme = theme === 'dark' ? 'light' : 'dark'"
      @refresh="loadData(username, true)"
      @open-token="showTokenBox = true; paletteOpen = false"
      @apply-user="applyUser($event)"
    />
  </div>
</template>