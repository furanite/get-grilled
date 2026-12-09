// Signs a packed Raspberry Pi release (made by scripts/pack-pi.mjs) with the PI_SIGNING_KEY secret.
// Runs in its own CI job with no npm packages installed: it uses only Node's built-in modules and
// pi/bundle.mjs, so nothing third-party ever runs next to the key.
// Before signing it checks that the bundle matches the manifest and unpacks cleanly.
// Run: node scripts/sign-pi.mjs <release folder>
import { readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { PROGRAM_FILES, checkBundle, signManifest } from '../pi/bundle.mjs'

const dir = process.argv[2] || 'release'
const key = process.env.PI_SIGNING_KEY || ''
const manifestBuf = readFileSync(join(dir, 'manifest.json'))
const m = JSON.parse(manifestBuf.toString('utf8'))
const names = readdirSync(dir).filter((n) => n.endsWith('.ggpkg'))
if (names.length !== 1 || names[0] !== m.bundle?.name) throw new Error(`Expected exactly ${m.bundle?.name} in ${dir}, found ${names.join(', ') || 'nothing'}`)
// Throws if the size, SHA-256, required files or any file hash don't match.
const files = checkBundle(readFileSync(join(dir, names[0])), m)
// The build job runs npm packages, so it is not trusted with the code the Pi runs: the program files in the
// bundle must be byte for byte the ones in this commit (checked out here, with no npm packages installed).
// Pass --src <folder> to compare with another copy of the repository (the tests do).
const si = process.argv.indexOf('--src')
const src = si > 0 ? process.argv[si + 1] : '.'
for (const f of PROGRAM_FILES) if (!readFileSync(join(src, f)).equals(files[f])) throw new Error(`${f} in the bundle is not the one in the repository; not signing.`)
if (!key.trim()) {
  console.log(`Checked ${m.version}; no PI_SIGNING_KEY, so it is not signed.`)
} else {
  writeFileSync(join(dir, 'manifest.sig'), signManifest(manifestBuf, key))
  console.log(`Checked and signed ${m.version}.`)
}
