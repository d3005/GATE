import React, { useEffect, useState, useMemo } from "react";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function SyllabusExplorer() {
  const [data, setData] = useState([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        setLoading(true);
        const res = await axios.get(`${API}/syllabus`);
        setData(res.data || []);
      } catch (e) {
        console.error(e);
        setError("Failed to fetch syllabus. Please try again.");
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return data;
    return data
      .map(s => ({
        ...s,
        topics: (s.topics || []).filter(t =>
          t.name.toLowerCase().includes(q) ||
          (t.resources || []).some(r => r.title.toLowerCase().includes(q))
        )
      }))
      .filter(s => (s.topics || []).length > 0);
  }, [data, query]);

  return (
    <div className="min-h-screen bg-gradient-to-b from-white to-slate-50 dark:from-zinc-900 dark:to-black">
      <div className="max-w-6xl mx-auto px-4 py-10">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl md:text-3xl font-semibold tracking-tight">GATE DSAI Syllabus Explorer</h1>
          <a href="https://github.com/DS-AI-GATE/dsai-gate" target="_blank" rel="noreferrer" className="text-sm text-blue-600 hover:underline">Source: dsai-gate</a>
        </div>

        <div className="mb-8">
          <input
            value={query}
            onChange={e => setQuery(e.target.value)}
            placeholder="Search topics or resources..."
            className="w-full rounded-lg border border-slate-300 dark:border-zinc-800 bg-white dark:bg-zinc-900 px-4 py-3 outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        {loading && (
          <div className="text-slate-500">Loading syllabus...</div>
        )}
        {error && (
          <div className="text-red-600 mb-4">{error}</div>
        )}

        {!loading && !error && (
          <div className="space-y-6">
            {filtered.map((subject, idx) => (
              <section key={idx} className="rounded-xl border border-slate-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 shadow-sm">
                <header className="px-5 py-4 border-b border-slate-200 dark:border-zinc-800">
                  <h2 className="text-xl font-medium">{subject.subject}</h2>
                </header>
                <ul className="divide-y divide-slate-200 dark:divide-zinc-800">
                  {(subject.topics || []).map((t, i) => (
                    <li key={i} className="p-5">
                      <div className="flex items-center justify-between">
                        <h3 className="text-base font-semibold">{t.name}</h3>
                      </div>
                      <div className="mt-3 flex flex-wrap gap-2">
                        {(t.resources || []).map((r, k) => (
                          <a
                            key={k}
                            href={r.url}
                            target="_blank"
                            rel="noreferrer"
                            className="text-sm rounded-md border border-blue-200 dark:border-blue-900/40 bg-blue-50 dark:bg-blue-900/20 px-3 py-1.5 text-blue-700 dark:text-blue-300 hover:bg-blue-100 dark:hover:bg-blue-900/30"
                          >
                            {r.title}
                          </a>
                        ))}
                      </div>
                    </li>
                  ))}
                </ul>
              </section>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
