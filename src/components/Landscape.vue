<script setup>
// 在同一像素网格上生成山脊与林线，缩放时保留台阶轮廓。
function ridge(points) {
  let path = 'M0 80'
  for (let i = 1; i < points.length; i++) {
    const [x0, y0] = points[i - 1]
    const [x1, y1] = points[i]
    for (let x = x0; x < x1; x++) {
      const y = y0 + (x - x0) * (y1 - y0) / (x1 - x0)
      path += 'V' + Math.round(y + Math.sin(x * 0.82) * 0.8) + 'H' + (x + 1)
    }
  }
  return path + 'V80Z'
}

const mountains = [
  [[0,60],[24,43],[33,48],[52,30],[70,41],[88,27],[96,35],[110,20],[129,39],[146,25],[161,39],[180,26]],
  [[0,69],[37,48],[52,54],[79,33],[92,46],[110,29],[123,43],[138,37],[151,49],[180,32]],
  [[0,76],[35,62],[52,47],[75,58],[91,51],[107,56],[135,39],[152,53],[169,42],[180,45]],
  [[0,80],[30,68],[48,66],[67,59],[92,70],[116,58],[130,60],[165,47],[180,50]]
].map(ridge)
const trees = Array.from({ length: 52 }, (_, i) => {
  const x = 3 + i * 3.5
  const y = 79 - Math.abs(x - 86) * .21 + Math.sin(i * .54) * 3
  const size = .25 + (i * 17 % 13) / 22
  return 'translate(' + x + ' ' + y + ') scale(' + size + ')'
})
</script>

<template>
  <svg class="landscape" viewBox="0 0 180 80" aria-hidden="true" shape-rendering="crispEdges">
    <defs>
      <path id="pine" d="M-1 0v-4h-6v-2h2v-3h2v-2h-2v-2h2v-3h1v-3h1v-4h2v4h1v3h1v3h2v2h-2v2h2v3h2v2h-6v4Z" />
      <pattern id="sky" width="4" height="4" patternUnits="userSpaceOnUse">
        <rect width=".45" height=".45" fill="currentColor" opacity=".2"/>
      </pattern>
    </defs>
    <path fill="url(#sky)" d="M0 0H180V80H0Z"/>
    <circle cx="135" cy="21" r="11" fill="#ffc76b"/>
    <path fill="var(--card)" d="M41 21h6v-3h5v-2h9v3h6v2h6v2H41zM116 24h9v-2h7v2h9v1h-25zM155 12h6V9h5V7h8v3h6v3h-25z"/>
    <path v-for="(d,i) in mountains" :key="i" :d="d" :fill="['#c6ecda','#93d9b7','#53b48f','#208567'][i]"/>
    <path fill="#eefff7" d="M99 31l11-11 11 11-7-4 1 4-5-5-5 6 1-5zM138 33l8-8 7 7-6-3-1 3-2-2z"/>
    <g fill="#115c4d">
      <use v-for="(t,i) in trees" :key="i" href="#pine" :transform="t"/>
      <path d="M0 60L40 69 76 76 96 79 130 68 155 66 180 56V80H0Z"/>
    </g>
    <g fill="#083e39">
      <use href="#pine" transform="translate(154 78) scale(1.45)"/>
      <use href="#pine" transform="translate(165 75) scale(2)"/>
      <use href="#pine" transform="translate(177 70) scale(1.35)"/>
      <use href="#pine" transform="translate(54 83) scale(1.24)"/>
      <path d="M109 80L153 73 180 65V80Z"/>
    </g>
    <path stroke="#205447" fill="none" stroke-width=".8" d="M77 16h2v1h2v-1h2m4-5h2v1h2v-1h2m0 9h2v1h2v-1h2"/>
  </svg>
</template>
