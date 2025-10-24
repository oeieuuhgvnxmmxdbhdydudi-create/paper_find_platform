import React, { useEffect, useMemo, useState } from 'react';
import useSWR from 'swr';
import axios from 'axios';
import PaperCard from '../components/PaperCard';

const BASE = process.env.NEXT_PUBLIC_BACKEND_URL || '';
const fetcher = (url: string) => axios.get((BASE || '') + url).then(res => res.data);

const SOURCE_OPTIONS: Array<{ value: string; label: string }> = [
  { value: 'arxiv', label: 'arXiv' },
  { value: 'semanticscholar', label: 'Semantic Scholar' },
  { value: 'openalex', label: 'OpenAlex' },
  { value: 'core', label: 'CORE' },
];

type Paper = {
  id: string;
  title: string;
  authors: string[];
  year?: number;
  source?: string;
  pdf_url?: string;
  [key: string]: any;
};

type SearchResponse = {
  query: string;
  total_est: number;
  next_from: number | null;
  results: Paper[];
  source_errors?: Record<string, string>;
};

export default function Home() {
  const [inputValue, setInputValue] = useState('');
  const [query, setQuery] = useState('');
  const [hasSearched, setHasSearched] = useState(false);
  const [from, setFrom] = useState(0);
  const [size, setSize] = useState(10);
  const [selectedSources, setSelectedSources] = useState<string[]>([]);
  const [yearFrom, setYearFrom] = useState('');
  const [yearTo, setYearTo] = useState('');
  const [oaOnly, setOaOnly] = useState(false);
  const [sortOrder, setSortOrder] = useState<'relevance' | 'year_desc' | 'year_asc'>('relevance');
  const [favorites, setFavorites] = useState<any[]>([]);

  const ready = query.trim().length > 0;

  const { data, error, isLoading } = useSWR<SearchResponse>(
    ready
      ? `/api/search?q=${encodeURIComponent(query)}&from=${from}&size=${size}${
          selectedSources.length ? `&sources=${selectedSources.join(',')}` : ''
        }${yearFrom ? `&year_gte=${yearFrom}` : ''}${yearTo ? `&year_lte=${yearTo}` : ''}${
          oaOnly ? '&oa_only=true' : ''
        }`
      : null,
    fetcher,
    { keepPreviousData: true },
  );

  useEffect(() => {
    setFrom(0);
  }, [query]);

  useEffect(() => {
    setFrom(0);
  }, [selectedSources, yearFrom, yearTo, oaOnly, size]);

  useEffect(() => {
    setFrom(0);
  }, [sortOrder, yearFrom, yearTo]);

  useEffect(() => {
    const saved = localStorage.getItem('favorites');
    if (saved) {
      try {
        setFavorites(JSON.parse(saved));
      } catch (err) {
        console.error('Failed to parse favorites', err);
      }
    }
  }, []);

  useEffect(() => {
    localStorage.setItem('favorites', JSON.stringify(favorites));
  }, [favorites]);

  const handleSearch = () => {
    const trimmed = inputValue.trim();
    setHasSearched(true);
    if (!trimmed) {
      setQuery('');
      return;
    }
    setQuery(trimmed);
  };

  const handleNext = () => {
    if (data && data.next_from !== null) {
      setFrom(data.next_from);
    }
  };

  const handlePrev = () => {
    const newFrom = Math.max(0, from - size);
    setFrom(newFrom);
  };

  const toggleSource = (source: string) => {
    setSelectedSources(prev =>
      prev.includes(source) ? prev.filter(s => s !== source) : [...prev, source],
    );
  };

  const toggleFavorite = (paper: any) => {
    const exists = favorites.some(fav => fav.id === paper.id);
    setFavorites(exists ? favorites.filter(fav => fav.id !== paper.id) : [...favorites, paper]);
  };

  const isFavorite = (paper: any) => favorites.some(fav => fav.id === paper.id);

  const displayedResults = useMemo(() => {
    if (!data?.results) return [];
    let results = [...data.results];

    const fromYear = parseInt(yearFrom, 10);
    if (!Number.isNaN(fromYear)) {
      results = results.filter(p => typeof p.year !== 'number' || p.year >= fromYear);
    }

    const toYear = parseInt(yearTo, 10);
    if (!Number.isNaN(toYear)) {
      results = results.filter(p => typeof p.year !== 'number' || p.year <= toYear);
    }

    if (sortOrder === 'year_desc') {
      results.sort((a, b) => (b.year ?? -Infinity) - (a.year ?? -Infinity));
    } else if (sortOrder === 'year_asc') {
      results.sort((a, b) => (a.year ?? Infinity) - (b.year ?? Infinity));
    }

    return results;
  }, [data, sortOrder, yearFrom, yearTo]);

  const hasResults = displayedResults.length > 0;

  return (
    <div className="relative min-h-screen overflow-x-hidden bg-slate-950 text-slate-100">
      <div className="pointer-events-none absolute inset-0 overflow-hidden">
        <div className="absolute -top-48 -left-32 h-96 w-96 rounded-full bg-cyan-500/25 blur-3xl" />
        <div className="absolute top-40 right-0 h-[28rem] w-[28rem] rounded-full bg-fuchsia-600/15 blur-3xl" />
        <div className="absolute bottom-0 left-1/2 h-80 w-80 -translate-x-1/2 rounded-full bg-indigo-500/15 blur-3xl" />
      </div>

      <div className="relative mx-auto flex max-w-5xl flex-col gap-12 px-6 py-12">
        <header className="relative overflow-hidden rounded-3xl border border-white/10 bg-white/5 px-8 py-10 shadow-2xl shadow-cyan-900/30 backdrop-blur-xl">
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_top,_rgba(56,189,248,0.25),_transparent_55%)]" />
          <div className="relative flex flex-col gap-6">
            <div className="flex flex-col gap-3">
              <div className="flex flex-col gap-2 md:flex-row md:items-center md:gap-6">
                <span className="inline-flex items-center rounded-full bg-gradient-to-r from-cyan-500/60 via-purple-500/50 to-blue-500/60 px-5 py-2 text-sm font-semibold tracking-[0.35em] text-white uppercase">
                  PAPERFIND
                </span>
                <span className="text-sm text-slate-400">
                  Search arXiv, Semantic Scholar, OpenAlex, and more in one place.
                </span>
              </div>
            </div>

            <div className="flex flex-col gap-3 md:flex-row">
              <div className="flex flex-1 items-center rounded-2xl border border-white/10 bg-slate-900/80 shadow-inner">
                <span className="px-4 text-sm font-semibold uppercase tracking-wide text-cyan-200">
                  PaperFind
                </span>
                <input
                  value={inputValue}
                  onChange={e => setInputValue(e.target.value)}
                  onKeyDown={e => {
                    if (e.key === 'Enter') {
                      handleSearch();
                    }
                  }}
                  placeholder="Search papers by topic, method, dataset, or author"
                  className="flex-1 border-0 bg-transparent px-2 py-3 text-base text-white placeholder:text-slate-500 focus:outline-none"
                />
              </div>
              <button
                onClick={handleSearch}
                className="rounded-2xl border border-cyan-400/60 bg-gradient-to-r from-cyan-500/80 via-cyan-500/70 to-blue-500/70 px-6 py-3 text-sm font-semibold text-white shadow-lg shadow-cyan-900/40 transition hover:shadow-cyan-500/30"
              >
                Search
              </button>
            </div>

            <div className="text-xs text-slate-500">
              Tip: combine the filters below to narrow by source, access, or publication year.
            </div>
          </div>
        </header>

        <section className="rounded-3xl border border-white/10 bg-white/5 p-6 shadow-2xl shadow-cyan-900/20 backdrop-blur-xl">
          <div className="mb-4 flex items-center justify-between gap-4">
            <div>
              <h2 className="text-lg font-semibold text-white">Filters</h2>
              <p className="text-sm text-slate-400">Select sources, publication range, access type, and ordering.</p>
            </div>
            <button
              className="rounded-full border border-white/10 px-3 py-1 text-xs text-slate-400 hover:border-cyan-400/40 hover:text-cyan-200"
              onClick={() => {
                setSelectedSources([]);
                setYearFrom('');
                setYearTo('');
                setOaOnly(false);
                setSortOrder('relevance');
                setSize(10);
              }}
            >
              Reset
            </button>
          </div>

          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            <div className="space-y-3">
              <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-400">Sources</h3>
              <div className="flex flex-wrap gap-2">
                {SOURCE_OPTIONS.map(({ value, label }) => (
                  <button
                    key={value}
                    onClick={() => toggleSource(value)}
                    className={`rounded-xl border px-4 py-2 text-sm transition ${
                      selectedSources.includes(value)
                        ? 'border-cyan-400/60 bg-cyan-500/20 text-cyan-100'
                        : 'border-white/10 bg-white/5 text-slate-300 hover:border-cyan-400/40 hover:text-cyan-100'
                    }`}
                  >
                    {label}
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-3">
              <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-400">Publication Range</h3>
              <div className="flex flex-col gap-3 sm:flex-row">
                <input
                  type="number"
                  value={yearFrom}
                  onChange={e => setYearFrom(e.target.value)}
                  placeholder="From"
                  className="w-full rounded-xl border border-white/10 bg-slate-900/70 px-4 py-2.5 text-sm text-slate-100 focus:border-cyan-400 focus:outline-none focus:ring-2 focus:ring-cyan-400/40"
                  min="1900"
                  max={new Date().getFullYear()}
                />
                <input
                  type="number"
                  value={yearTo}
                  onChange={e => setYearTo(e.target.value)}
                  placeholder="To"
                  className="w-full rounded-xl border border-white/10 bg-slate-900/70 px-4 py-2.5 text-sm text-slate-100 focus:border-cyan-400 focus:outline-none focus:ring-2 focus:ring-cyan-400/40"
                  min="1900"
                  max={new Date().getFullYear()}
                />
              </div>
            </div>

            <div className="space-y-3">
              <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-400">Open Access</h3>
              <label className="flex items-center gap-3 rounded-2xl border border-white/10 bg-slate-900/60 px-4 py-2.5 text-sm text-slate-200">
                <input
                  type="checkbox"
                  checked={oaOnly}
                  onChange={e => setOaOnly(e.target.checked)}
                  className="h-4 w-4 rounded border-cyan-500/40 bg-transparent text-cyan-400 focus:ring-cyan-400/50"
                />
                Show papers with direct PDF links only
              </label>
            </div>

            <div className="space-y-3">
              <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-400">Sort</h3>
              <select
                value={sortOrder}
                onChange={e => setSortOrder(e.target.value as 'relevance' | 'year_desc' | 'year_asc')}
                className="w-full rounded-xl border border-white/10 bg-slate-900/70 px-4 py-2.5 text-sm text-slate-100 focus:border-cyan-400 focus:outline-none focus:ring-2 focus:ring-cyan-400/40"
              >
                <option value="relevance">Relevance (default)</option>
                <option value="year_desc">Newest first</option>
                <option value="year_asc">Oldest first</option>
              </select>
            </div>

            <div className="space-y-3">
              <h3 className="text-sm font-semibold uppercase tracking-wide text-slate-400">Results per page</h3>
              <select
                value={size}
                onChange={e => {
                  const nextSize = parseInt(e.target.value, 10);
                  if (!Number.isNaN(nextSize)) {
                    setSize(nextSize);
                  }
                }}
                className="w-full rounded-xl border border-white/10 bg-slate-900/70 px-4 py-2.5 text-sm text-slate-100 focus:border-cyan-400 focus:outline-none focus:ring-2 focus:ring-cyan-400/40"
              >
                {[5, 10, 20, 30, 40].map(opt => (
                  <option key={opt} value={opt}>
                    {opt}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </section>

        <section className="space-y-6">
          {!hasSearched && (
            <div className="rounded-3xl border border-white/10 bg-white/5 p-6 text-center text-sm text-slate-300 backdrop-blur">
              Start by entering a topic, technique, or dataset name above.
            </div>
          )}

          {error && (
            <div className="rounded-3xl border border-rose-500/40 bg-rose-500/10 p-6 text-center text-rose-200 backdrop-blur">
              Error loading results: {error.message || 'Unknown error'}
            </div>
          )}

          {isLoading && ready && (
            <div className="rounded-3xl border border-white/10 bg-white/5 p-6 text-center text-slate-300 backdrop-blur">
              Loading papers…
            </div>
          )}

          {ready && !isLoading && !error && !hasResults && hasSearched && (
            <div className="rounded-3xl border border-white/10 bg-white/5 p-6 text-center text-sm text-slate-300 backdrop-blur">
              No results found for "{query}". Try different keywords or broaden your filters.
            </div>
          )}

          {hasResults && (
            <div className="space-y-6">
              <div className="flex flex-col gap-2 rounded-2xl border border-white/10 bg-white/5 p-5 text-sm text-slate-300 backdrop-blur">
                <div>
                  Found <span className="font-semibold text-cyan-200">{data?.total_est ?? 0}</span> papers for "{query}".
                  {displayedResults.length !== (data?.results?.length ?? 0) && (
                    <span className="ml-2 text-slate-500">Showing {displayedResults.length} after local filters.</span>
                  )}
                </div>
                {data?.source_errors && Object.keys(data.source_errors).length > 0 && (
                  <div className="text-xs text-rose-300">
                    Some sources reported errors: {Object.entries(data.source_errors).map(([key, val]) => `${key}: ${val}`).join('; ')}
                  </div>
                )}
              </div>

              <div className="space-y-5">
                {displayedResults.map((paper: Paper) => (
                  <PaperCard key={paper.id} paper={paper} onToggleFavorite={toggleFavorite} isFavorite={isFavorite(paper)} />
                ))}
              </div>

              <div className="flex flex-col items-center justify-between gap-4 rounded-2xl border border-white/10 bg-white/5 p-5 text-sm text-slate-300 backdrop-blur md:flex-row">
                <button
                  onClick={handlePrev}
                  disabled={from === 0}
                  className={`flex items-center gap-2 rounded-full border px-4 py-2 transition ${
                    from === 0
                      ? 'cursor-not-allowed border-white/5 bg-white/5 text-slate-600'
                      : 'border-white/10 bg-white/10 text-slate-200 hover:border-cyan-400/40 hover:text-cyan-100'
                  }`}
                >
                  ? Prev
                </button>

                <div className="text-xs uppercase tracking-wide text-slate-400">
                  {displayedResults.length > 0
                    ? `Showing ${from + 1}-${from + displayedResults.length} of ${data?.total_est ?? displayedResults.length}`
                    : 'No results on this page'}
                </div>

                <button
                  onClick={handleNext}
                  disabled={data?.next_from === null}
                  className={`flex items-center gap-2 rounded-full border px-4 py-2 transition ${
                    data?.next_from === null
                      ? 'cursor-not-allowed border-white/5 bg-white/5 text-slate-600'
                      : 'border-white/10 bg-white/10 text-slate-200 hover:border-cyan-400/40 hover:text-cyan-100'
                  }`}
                >
                  Next ?
                </button>
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}


