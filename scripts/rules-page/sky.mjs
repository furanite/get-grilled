// Draws the hanging category icons behind public/rules.html.
// Run: npx esbuild src/lib/caticons.ts --format=esm --outfile=scripts/rules-page/caticons.mjs && node scripts/rules-page/sky.mjs public/rules.html (then delete caticons.mjs)
import { catIconSvg } from './caticons.mjs'
import { readFileSync, writeFileSync } from 'node:fs'
const file = process.argv[2]
let html = readFileSync(file, 'utf8')
const ids = ['circuits','code','space','science','math','ai','flags','sports','inventions','structures','gaming','history','networks','riddles','power','cars','geography','records','python','animals']
let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647)
const left = ids.slice(0, 7), right = ids.slice(7, 14), top = ids.slice(14)
const hang = (id, cls, x, xm, len, size) => {
  const d = (6 + rnd() * 4).toFixed(1), delay = (-rnd() * 8).toFixed(1)
  return `<span class="hang ${cls}" style="--x:${x}%;--xm:${xm}%;--len:${len}px;--s:${size}px;--d:${d}s;--dl:${delay}s">${catIconSvg(id)}</span>`
}
const side = (list, from, to) => list.map((id, i) => hang(id, 'side', (from + ((to - from) * i) / (list.length - 1) + (rnd() - 0.5) * 2).toFixed(1), 50, Math.round(40 + ((i * 263) % 7) * 95 + rnd() * 50), Math.round(50 + rnd() * 30)))
const hangs = [
  ...side(left, 2.5, 19), ...side(right, 81, 97.5),
  ...top.map((id, i) => hang(id, 'top', (26 + (48 * i) / (top.length - 1)).toFixed(1), (8 + (84 * i) / (top.length - 1)).toFixed(1), Math.round(8 + rnd() * 24), 40)),
].join('\n')
const sky = `<div class="sky" aria-hidden="true">\n${hangs}\n</div>`
const css = `
/* Background: Get Grilled category icons hanging on threads, swaying gently (still when reduced motion is on). */
.sky { position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden }
.hang { position: absolute; top: 0; left: var(--x); width: var(--s); transform-origin: 50% 0; animation: sway var(--d) ease-in-out var(--dl) infinite alternate; opacity: .6 }
@media (max-width: 860px) { .hang.side { display: none } .hang.top { left: var(--xm) } }
.hang::before { content: ""; display: block; width: 1px; height: var(--len); margin: 0 auto; background: linear-gradient(rgba(245,205,114,0), rgba(245,205,114,.55)) }
.hang svg { display: block; width: 100%; height: auto; overflow: visible }
@keyframes sway { from { transform: translateX(-50%) rotate(-5deg) } to { transform: translateX(-50%) rotate(5deg) } }
@media (prefers-reduced-motion: reduce) { .hang { animation: none; transform: translateX(-50%) } }
.sky .ci-s1 { stop-color: #d39a3c } .sky .ci-s2 { stop-color: #f5cd72 } .sky .ci-s3 { stop-color: #fff3d6 }
.sky .ci-main { stroke-width: 2.4; color: #f5cd72; filter: drop-shadow(0 0 4px rgba(245,205,114,.45)) }
.sky .ci-l, .sky .ci-r, .sky .ci-glow, .sky .ci-core { display: none }
.wrap { position: relative; z-index: 1 }
@media print { .sky { display: none } }
`
html = html.replace(/<div class="sky"[\s\S]*?<\/div>\n/, '')
html = html.replace(/\n\/\* Background: Get Grilled[\s\S]*?@media print \{ \.sky \{ display: none \} \}\n/, '\n')
html = html.replace('</style>', css + '</style>')
html = html.replace('<body>\n', '<body>\n' + sky + '\n')
writeFileSync(file, html)
