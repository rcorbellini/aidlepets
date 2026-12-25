// As horas como a pessoa fala: "22:00" hoje, "amanhã 04:00", "sáb 20:00". No fuso do celular.
const DAYS = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb']
const pad = (n) => (n < 10 ? '0' : '') + n

export const clock = (iso) => { const d = new Date(iso); return `${pad(d.getHours())}:${pad(d.getMinutes())}` }

export function when(iso, now) {
  const d = new Date(iso), a = new Date(now)
  const days = Math.round((new Date(d.getFullYear(), d.getMonth(), d.getDate()) - new Date(a.getFullYear(), a.getMonth(), a.getDate())) / 86400000)
  return days <= 0 ? clock(iso) : `${days === 1 ? 'amanhã' : DAYS[d.getDay()]} ${clock(iso)}`
}
