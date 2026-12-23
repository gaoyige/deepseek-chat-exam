import type { Source } from '../types'

export default function SearchSources({ sources }: { sources: Source[] }) {
  if (!sources || sources.length === 0) return null

  const seen = new Set<string>()
  const unique = sources.filter((s) => {
    if (!s?.url || seen.has(s.url)) return false
    seen.add(s.url)
    return true
  })

  return (
    <div className="sources">
      <div className="sources-head">已联网搜索 · {unique.length} 个来源</div>
      <ul>
        {unique.map((s, i) => (
          <li key={i}>
            <a href={s.url} target="_blank" rel="noreferrer">
              {s.title || s.url}
            </a>
          </li>
        ))}
      </ul>
    </div>
  )
}
