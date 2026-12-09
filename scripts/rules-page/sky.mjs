// Draws the floating category icons behind public/rules.html.
// Run: npx esbuild src/lib/caticons.ts --format=esm --outfile=scripts/rules-page/caticons.mjs && node scripts/rules-page/sky.mjs public/rules.html (then delete caticons.mjs)
import { catIconSvg } from './caticons.mjs'
import { readFileSync, writeFileSync } from 'node:fs'
const file = process.argv[2]
let html = readFileSync(file, 'utf8')
const ids = ['circuits','code','space','science','math','ai','flags','sports','inventions','structures','gaming','history','networks','riddles','power','cars','geography','records','python','animals','dsa','body','food','words','thermo','cyber','digital','saudi']
let seed = 11; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647)
// Three depths: far (small, soft, dim, slow), mid, near (big, bright, faster). Spread on a jittered grid so they don't clump.
const layers = [
  { cls: 'far', n: 12, size: [22, 34] },
  { cls: 'mid', n: 10, size: [44, 62] },
  { cls: 'near', n: 6, size: [86, 128] },
]
let k = 0
const parts = []
for (const L of layers) {
  const cols = Math.ceil(Math.sqrt(L.n * 1.6)), rows = Math.ceil(L.n / cols)
  for (let i = 0; i < L.n; i++) {
    const c = i % cols, r = Math.floor(i / cols)
    const x = ((c + 0.15 + rnd() * 0.7) / cols) * 104 - 2
    const y = ((r + 0.15 + rnd() * 0.7) / rows) * 100
    const s = Math.round(L.size[0] + rnd() * (L.size[1] - L.size[0]))
    const d = (8 + rnd() * 8).toFixed(1), dl = (-rnd() * 12).toFixed(1), rot = Math.round((rnd() - 0.5) * 40)
    parts.push(`<span class="fl ${L.cls}" style="--x:${x.toFixed(1)}%;--y:${y.toFixed(1)}%;--s:${s}px;--r:${rot}deg;--d:${d}s;--dl:${dl}s">${catIconSvg(ids[k++ % ids.length])}</span>`)
  }
}
const sky = `<div class="sky" aria-hidden="true">\n${parts.join('\n')}\n</div>`
const css = `
/* Background: Get Grilled category icons floating at three depths (still when reduced motion is on). */
.sky { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden }
.sky { perspective: 900px }
.fl { position: absolute; left: var(--x); top: var(--y); width: var(--s); margin: calc(var(--s) / -2) 0 0 calc(var(--s) / -2); transform-style: preserve-3d; animation: drift var(--d) ease-in-out var(--dl) infinite alternate }
.fl svg { display: block; width: 100%; height: auto; overflow: visible; transform: rotate(var(--r)) }
/* Depth: far icons small, soft and dim; near icons big, bright, with a gold edge that reads as thickness and a shadow below. */
.fl.far { opacity: .25; filter: blur(1.6px) }
.fl.far svg { filter: drop-shadow(.6px .6px 0 #6a430d) }
.fl.mid { opacity: .5; filter: blur(.4px) }
.fl.mid svg { filter: drop-shadow(1px 1px 0 #8a5a14) drop-shadow(1px 1px 0 #6a430d) drop-shadow(3px 6px 6px rgba(0,0,0,.5)) }
.fl.near { opacity: .85 }
.fl.near svg { filter: drop-shadow(1px 1px 0 #a06a18) drop-shadow(1px 1px 0 #8a5a14) drop-shadow(1px 1px 0 #74490f) drop-shadow(1px 1px 0 #5c390b) drop-shadow(6px 14px 12px rgba(0,0,0,.6)) }
/* Each icon turns slowly in 3D as it bobs, so its face catches the light at different angles. */
@keyframes drift { from { transform: translate3d(0, -10px, 0) rotateX(14deg) rotateY(-28deg) } to { transform: translate3d(0, 10px, 0) rotateX(-10deg) rotateY(28deg) } }
.fl.near { animation-name: driftnear }
@keyframes driftnear { from { transform: translate3d(0, -18px, 0) rotateX(16deg) rotateY(-32deg) } to { transform: translate3d(0, 18px, 0) rotateX(-12deg) rotateY(32deg) } }
@media (prefers-reduced-motion: reduce) { .fl { animation: none; transform: rotateX(10deg) rotateY(-20deg) } }
.sky .ci-s1 { stop-color: #d39a3c } .sky .ci-s2 { stop-color: #f5cd72 } .sky .ci-s3 { stop-color: #fff3d6 }
.sky .ci-main { stroke-width: 2.4; color: #f5cd72 }
.sky .ci-l, .sky .ci-r, .sky .ci-glow, .sky .ci-core { display: none }
.wrap { position: relative; z-index: 1 }
@media print { .sky { display: none } }
`
html = html.replace(/<div class="sky"[\s\S]*?<\/div>\n\n?/, '')
html = html.replace(/\n\/\* Background: Get Grilled[\s\S]*?@media print \{ \.sky \{ display: none \} \}\n/, '\n')
html = html.replace('</style>', css + '</style>')
html = html.replace('<body>\n', '<body>\n' + sky + '\n')
writeFileSync(file, html)
