<div align="center">

# ❯ portfolio

**一个用 GitHub API 驱动的个人作品集网站** · *A GitHub-powered personal portfolio site*

[中文](#中文) · [English](#english)

![Vue](https://img.shields.io/badge/Vue-3.5-42b883?style=flat&logo=vue.js&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-6-646cff?style=flat&logo=vite&logoColor=white)
![GitHub API](https://img.shields.io/badge/GitHub-REST%20API-181717?style=flat&logo=github&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-8b949e?style=flat)

</div>

---

## 中文

### 简介

`portfolio` 是一个单页个人作品集网站：顶栏品牌导航 → Hero 首屏自我介绍 → 项目展示 → 动态时间线。所有数据实时来自 GitHub REST API，无需后端、无需数据库——打开就是一个站在线更新的个人站。

### 特性

- **品牌化首屏** — logo、站名、头像、bio、since / location / 公司 信息带，一站展示"我是谁"
- **项目展示** — 编号卡片（01 / 02 / …）、搜索、语言筛选、四种排序、语言分布条
- **动态时间线** — 最近 90 天的 GitHub 公开事件（star / push / fork / PR / issue…），同仓库连续 push 自动合并
- **暗色 / 亮色主题** — 一键切换，记忆偏好
- **墨色简洁设计** — 等宽字体 + 青碧点缀 + 细网格背景，代码美学
- **细节** — 导航滚动高亮（scroll spy）、锚点平滑滚动、SVG favicon、响应式布局
- **健壮性** — 数据缓存 10 分钟；API 限流（403）时自动回退旧缓存，不白屏
- **可换用户** — 顶栏输入任意 GitHub 用户名即可预览别人的数据（默认用户可配置）

### 技术栈

| 层 | 技术 |
|---|---|
| 框架 | Vue 3（Composition API，无构建魔法） |
| 构建 | Vite 6 |
| 数据 | GitHub REST API（无 token，公开接口） |
| 样式 | 纯 CSS（自定义属性双主题） |

### 快速开始

```bash
# 1. 安装依赖
npm install

# 2. 修改配置（可选）：src/config.js
#    - SITE：站名、logo 字母、标语、首屏文案
#    - DEFAULT_USERNAME：默认展示的 GitHub 用户名

# 3. 启动开发服务器
npm run dev          # http://localhost:5180

# 4. 生产构建
npm run build        # 产物在 dist/
npm run preview      # 本地预览构建产物
```

### 项目结构

```
src/
├── config.js               # 站点配置（站名/文案/默认用户）★ 最常改的文件
├── App.vue                 # 页面骨架：Hero / 项目 / 动态 + 数据获取逻辑
├── langColors.js           # 语言色板
├── style.css               # 全部样式（双主题变量在此）
└── components/
    ├── SiteNav.vue         # 顶栏：logo + 锚点导航 + scroll spy
    ├── RepoCard.vue        # 项目卡片
    ├── ActivityFeed.vue    # 活动时间线（事件合并逻辑）
    └── SiteFooter.vue      # 页脚
```

### 说明

- **速率限制**：无 token 时 GitHub API 为 60 次/IP/小时。站内有 10 分钟缓存 + 403 回退，日常使用足够；重度使用可在 `ghFetch` 里加自己的 token。
- **数据范围**：公开仓库、公开事件（最近 90 天）、用户资料。

### License

MIT

---

## English

### About

`portfolio` is a single-page personal portfolio site: branded nav → hero intro → projects → activity timeline. All data comes live from the GitHub REST API — no backend, no database. Open it and it's a personal site that updates itself.

### Features

- **Branded hero** — logo, site name, avatar, bio, and a since / location / company strip
- **Projects** — numbered cards (01 / 02 / …), search, language filter, four sort modes, language distribution bar
- **Activity timeline** — public GitHub events from the last 90 days (stars / pushes / forks / PRs / issues…), with consecutive pushes to the same repo merged into one line
- **Dark / light theme** — one-click toggle, preference remembered
- **Ink-minimal design** — monospace type, teal accent, subtle grid background, code aesthetic
- **Details** — scroll-spy nav highlighting, smooth anchors, SVG favicon, responsive layout
- **Resilience** — 10-minute data cache; falls back to stale cache on API rate limit (403) instead of showing an empty page
- **Any user** — type any GitHub username in the nav to preview their data (default user is configurable)

### Tech stack

Vue 3 (Composition API) · Vite 6 · GitHub REST API (tokenless, public endpoints) · plain CSS with themed custom properties

### Quick start

```bash
npm install
# optional: edit src/config.js — SITE (name, tagline, hero copy)
#           and DEFAULT_USERNAME
npm run dev           # http://localhost:5180
npm run build         # output in dist/
```

### Configuration

Almost everything brand-related lives in **`src/config.js`**:

```js
export const SITE = {
  name: 'otryspase',      // site name
  logoText: 'ot',         // logo monogram
  tagline: '…',           // tagline
  heroTitle: […],         // hero heading lines
  heroSubtitle: '…',      // hero intro
}
export const DEFAULT_USERNAME = 'your-github-username'
```

### Notes

- **Rate limit**: tokenless GitHub API allows 60 requests/IP/hour. The site caches for 10 minutes and falls back to stale cache on 403. For heavy use, add a token in `ghFetch`.
- **Data**: public repos, public events (last 90 days), user profile.

### License

MIT

---

<div align="center">

*designed &amp; built with vue + vite*

</div>