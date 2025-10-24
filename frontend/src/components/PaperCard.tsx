import React, { useState } from 'react'
import axios from 'axios'

const BASE = process.env.NEXT_PUBLIC_BACKEND_URL || ''

interface PaperCardProps {
  paper: any
  onToggleFavorite?: (paper: any) => void
  isFavorite?: boolean
}

export default function PaperCard({ paper, onToggleFavorite, isFavorite }: PaperCardProps) {
  const [loading, setLoading] = useState(false)
  const [summary, setSummary] = useState<any>(null)
  const [expanded, setExpanded] = useState(false)

  const doSummarize = async () => {
    if (!paper.abstract) return
    setLoading(true)
    try {
      const res = await axios.post((BASE || '') + '/api/summarize', { abstract: paper.abstract }, { timeout: 5000 })
      setSummary(res.data)
    } catch (e: any) {
      setSummary({ error: e.toString() })
    } finally {
      setLoading(false)
    }
  }

  const handleDownload = () => {
    if (!paper.pdf_url) return
    const query = new URLSearchParams({
      pdf_url: paper.pdf_url,
      title: paper.title || ''
    })
    const target = `${BASE || ''}/api/download?${query.toString()}`
    window.open(target, '_blank', 'noopener')
  }

  const toggleFavorite = () => {
    if (onToggleFavorite) {
      onToggleFavorite(paper)
    }
  }

  const keywordChips = (summary?.keywords || []).slice(0, 6)

  return (
    <div className="group relative overflow-hidden rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur-lg shadow-xl shadow-cyan-900/20 transition transform hover:-translate-y-1 hover:border-cyan-400/50 hover:shadow-cyan-500/30">
      <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500 bg-gradient-to-br from-cyan-500/10 via-transparent to-purple-500/10 pointer-events-none" />
      <div className="relative flex flex-col gap-4">
        <div className="flex flex-col md:flex-row md:items-start md:justify-between gap-4">
          <div className="flex-1 space-y-2">
            <a
              href={paper.url}
              target="_blank"
              rel="noreferrer"
              className="text-xl font-semibold text-cyan-200 hover:text-white transition-colors leading-snug"
            >
              {paper.title}
            </a>
            <div className="text-sm text-slate-300">
              {(paper.authors && paper.authors.length > 0)
                ? paper.authors.slice(0, 5).join(', ') + (paper.authors.length > 5 ? ' et al.' : '')
                : 'Unknown Authors'}{' '}
              • <span className="text-slate-400">{paper.year || 'N.d.'}</span>
            </div>
            <div className="flex flex-wrap gap-2 text-xs">
              {paper.venue && (
                <span className="rounded-full bg-white/10 px-3 py-1 uppercase tracking-wide text-slate-300">
                  {paper.venue}
                </span>
              )}
              {paper.source && (
                <span className="rounded-full bg-cyan-500/15 px-3 py-1 text-cyan-200 capitalize">
                  {paper.source}
                </span>
              )}
              {paper.is_oa && (
                <span className="rounded-full bg-emerald-500/20 px-3 py-1 text-emerald-200">
                  Open Access
                </span>
              )}
              {typeof paper.citations === 'number' && (
                <span className="rounded-full bg-fuchsia-500/15 px-3 py-1 text-fuchsia-200">
                  Citations: {paper.citations}
                </span>
              )}
            </div>
          </div>
          <div className="flex items-center gap-2 self-end md:self-start">
            {onToggleFavorite && (
              <button
                onClick={toggleFavorite}
                className={`flex items-center gap-2 rounded-full border px-3 py-1.5 text-sm transition ${
                  isFavorite
                    ? 'border-amber-400/60 bg-amber-500/20 text-amber-200'
                    : 'border-white/10 bg-white/5 text-slate-200 hover:border-amber-400/40 hover:text-amber-200'
                }`}
                title={isFavorite ? 'Remove from favorites' : 'Add to favorites'}
              >
                <span aria-hidden>★</span>
                <span>{isFavorite ? 'Favorited' : 'Favorite'}</span>
              </button>
            )}
            {paper.pdf_url && (
              <button
                onClick={handleDownload}
                className="flex items-center gap-2 rounded-full border border-white/10 bg-white/5 px-3 py-1.5 text-sm text-emerald-200 transition hover:border-emerald-400/40 hover:text-emerald-100"
                title="Download PDF"
              >
                <span aria-hidden>⬇</span>
                <span>PDF</span>
              </button>
            )}
            <button
              onClick={doSummarize}
              disabled={loading}
              className={`flex items-center gap-2 rounded-full border px-3 py-1.5 text-sm transition ${
                loading
                  ? 'border-cyan-500/40 bg-cyan-500/10 text-cyan-200 cursor-wait'
                  : 'border-cyan-400/50 bg-cyan-500/10 text-cyan-100 hover:border-cyan-300 hover:bg-cyan-500/20'
              }`}
            >
              <span aria-hidden>✨</span>
              <span>{loading ? 'Summarizing…' : 'Summarize'}</span>
            </button>
          </div>
        </div>

        {paper.abstract && (
          <div
            className="cursor-pointer text-sm leading-relaxed text-slate-200"
            onClick={() => setExpanded(!expanded)}
          >
            {expanded ? paper.abstract : `${paper.abstract.substring(0, 320)}${paper.abstract.length > 320 ? '…' : ''}`}
            <div className="mt-1 text-xs uppercase tracking-wide text-slate-400">
              {expanded ? 'Collapse abstract' : 'Expand abstract'}
            </div>
          </div>
        )}

        {summary && (
          <div className="rounded-2xl border border-white/10 bg-gradient-to-br from-slate-900/80 via-slate-900/60 to-slate-800/60 p-4 text-sm text-slate-200 shadow-inner shadow-cyan-500/10">
            {summary.error && <div className="text-rose-300">Error: {summary.error}</div>}

            {summary.background && summary.background.length > 0 && (
              <div className="mb-3">
                <div className="font-semibold text-cyan-200">Background</div>
                <p className="mt-1 text-slate-200/90">{summary.background.join(' ')}</p>
              </div>
            )}

            {summary.method && summary.method.length > 0 && (
              <div className="mb-3">
                <div className="font-semibold text-cyan-200">Method</div>
                <p className="mt-1 text-slate-200/90">{summary.method.join(' ')}</p>
              </div>
            )}

            {summary.results && summary.results.length > 0 && (
              <div className="mb-3">
                <div className="font-semibold text-cyan-200">Results</div>
                <p className="mt-1 text-slate-200/90">{summary.results.join(' ')}</p>
              </div>
            )}

            {summary.conclusion && summary.conclusion.length > 0 && (
              <div className="mb-3">
                <div className="font-semibold text-cyan-200">Conclusion</div>
                <p className="mt-1 text-slate-200/90">{summary.conclusion.join(' ')}</p>
              </div>
            )}

            {keywordChips.length > 0 && (
              <div className="mt-3">
                <div className="font-semibold text-cyan-200">Keywords</div>
                <div className="mt-2 flex flex-wrap gap-2">
                  {keywordChips.map((k: string, i: number) => (
                    <span
                      key={i}
                      className="rounded-full bg-cyan-500/15 px-3 py-1 text-xs uppercase tracking-wide text-cyan-200"
                    >
                      {k}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {summary.bullets && summary.bullets.length > 0 && (
              <div className="mt-3">
                <div className="font-semibold text-cyan-200">Key Points</div>
                <ul className="mt-2 space-y-2 text-slate-200/90">
                  {summary.bullets.map((b: string, i: number) => (
                    <li key={i} className="flex gap-2">
                      <span aria-hidden>•</span>
                      <span>{b}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
