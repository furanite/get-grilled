import type { Lang, ThemeId } from './types'

export interface ThemeInfo {
  id: ThemeId
  name: string
  nameAr: string
  nameUr: string
  nameTr: string
  blurbAr: string
  blurbUr: string
  blurbTr: string
  swatch: string
  blurb: string
}

export const THEMES: ThemeInfo[] = [
  { id: 'amethyst', name: 'Royal Amethyst', nameAr: 'الجمشت الملكي', nameUr: 'شاہی جامنی', nameTr: 'Kraliyet Ametisti', swatch: 'linear-gradient(135deg,#3c1b72,#f5cd72)', blurb: 'Plum, violet and gold foil', blurbAr: 'البرقوقي والبنفسجي ورقائق الذهب', blurbUr: 'آلو بخارا، بنفشی اور سنہری ورق', blurbTr: 'Erik moru, menekşe ve altın varak' },
  { id: 'emerald', name: 'Emerald Oasis', nameAr: 'واحة الزمرد', nameUr: 'زمرد نخلستان', nameTr: 'Zümrüt Vaha', swatch: 'linear-gradient(135deg,#105a4a,#e9c47f)', blurb: 'Emerald, teal and brass', blurbAr: 'الزمرد والفيروزي والنحاس', blurbUr: 'زمرد، فیروزی اور پیتل', blurbTr: 'Zümrüt, camgöbeği ve pirinç' },
  { id: 'neon', name: 'Neon Circuit', nameAr: 'دائرة النيون', nameUr: 'نیون سرکٹ', nameTr: 'Neon Devre', swatch: 'linear-gradient(135deg,#14164a,#2ef2ff 60%,#ff3fd8)', blurb: 'Indigo, cyan and magenta', blurbAr: 'النيلي والسماوي والأرجواني', blurbUr: 'نیلگوں، آسمانی اور گلابی', blurbTr: 'Çivit, camgöbeği ve macenta' },
  { id: 'onyx', name: 'Black & Gold', nameAr: 'الأسود والذهبي', nameUr: 'سیاہ و سنہری', nameTr: 'Siyah ve Altın', swatch: 'linear-gradient(135deg,#050403 40%,#f2cd6b)', blurb: 'Gloss black and polished gold', blurbAr: 'أسود لامع وذهب مصقول', blurbUr: 'چمکدار سیاہ اور صیقل سونا', blurbTr: 'Parlak siyah ve cilalı altın' },
  { id: 'rivals', name: 'Red vs Blue', nameAr: 'الأحمر ضد الأزرق', nameUr: 'سرخ بمقابلہ نیلا', nameTr: 'Kırmızı - Mavi', swatch: 'linear-gradient(135deg,#ff3d5a,#14287a)', blurb: 'Head-to-head red and cobalt', blurbAr: 'الأحمر والكوبالتي وجهًا لوجه', blurbUr: 'آمنے سامنے سرخ اور کوبالٹ', blurbTr: 'Karşı karşıya kırmızı ve kobalt' },
  { id: 'ember', name: 'Molten Ember', nameAr: 'الجمر المنصهر', nameUr: 'پگھلتا انگارہ', nameTr: 'Erimiş Kor', swatch: 'linear-gradient(135deg,#6e1322,#ffb64a)', blurb: 'Crimson and molten orange', blurbAr: 'القرمزي والبرتقالي المنصهر', blurbUr: 'قرمزی اور پگھلا نارنجی', blurbTr: 'Kızıl ve erimiş turuncu' },
  { id: 'heritage', name: 'Heritage', nameAr: 'التراث', nameUr: 'ورثہ', nameTr: 'Miras', swatch: 'linear-gradient(135deg,#0f5257,#e5b95e)', blurb: 'Najdi, Sadu and Asiri art', blurbAr: 'فنون نجد والسدو وعسير', blurbUr: 'نجدی، سدو اور عسیری فن', blurbTr: 'Necd, Sadu ve Asir sanatı' },
]

/** Day of week and hour in Riyadh, whatever the device's own time zone is. */
function riyadhNow(now = new Date()) {
  const parts = new Intl.DateTimeFormat('en-US', { timeZone: 'Asia/Riyadh', weekday: 'short', hour: 'numeric', minute: 'numeric', hourCycle: 'h23' }).formatToParts(now)
  const get = (t: string) => parts.find((p) => p.type === t)?.value ?? ''
  return { day: get('weekday'), hour: Number(get('hour')), minute: Number(get('minute')) }
}

/** The Heritage theme is open on Fridays from 12:00 to midnight, Riyadh time. */
export function heritageOpen(now = new Date()) {
  const { day, hour } = riyadhNow(now)
  return day === 'Fri' && hour >= 12
}

/** Milliseconds until the next Friday 12:00 in Riyadh (UTC+3, no daylight saving). */
export function msUntilHeritage(now = new Date()) {
  const riyadh = new Date(now.getTime() + 3 * 3600_000)
  const target = new Date(riyadh)
  const daysAhead = (5 - riyadh.getUTCDay() + 7) % 7
  target.setUTCDate(riyadh.getUTCDate() + daysAhead)
  target.setUTCHours(12, 0, 0, 0)
  if (target.getTime() <= riyadh.getTime()) target.setUTCDate(target.getUTCDate() + 7)
  return target.getTime() - riyadh.getTime()
}

export function formatCountdown(ms: number, lang: Lang) {
  const d = Math.floor(ms / 86400_000)
  const h = Math.floor((ms % 86400_000) / 3600_000)
  const m = Math.floor((ms % 3600_000) / 60_000)
  if (lang === 'ar') return `${d} يوم ${h} ساعة ${m} دقيقة`
  if (lang === 'ur') return `${d} دن ${h} گھنٹے ${m} منٹ`
  if (lang === 'tr') return `${d} g ${h} sa ${m} dk`
  return `${d}d ${h}h ${m}m`
}
