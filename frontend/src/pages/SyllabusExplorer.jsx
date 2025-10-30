import React, { useEffect, useMemo, useState } from "react";
import axios from "axios";
import * as Dialog from "@radix-ui/react-dialog";
import ContentViewer from "../components/ContentViewer";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const NeonCard = ({ title, summary, onClick }) => (
  <button
    onClick={onClick}
    className="group relative w-full rounded-2xl p-0.5 focus:outline-none"
  >
    <div className="absolute -inset-0.5 rounded-2xl bg-[conic-gradient(at_top_left,_var(--tw-gradient-stops))] from-fuchsia-500 via-cyan-400 to-indigo-500 opacity-60 blur-sm transition group-hover:opacity-100"></div>
    <div className="relative rounded-2xl bg-white dark:bg-zinc-950 p-5 border border-slate-200/60 dark:border-zinc-800/60 transition-transform group-hover:-translate-y-0.5">
      <h3 className="text-lg font-semibold tracking-tight">{title}</h3>
      <p className="mt-2 text-sm text-slate-600 dark:text-slate-300 line-clamp-3">{summary}</p>
      <div className="mt-4 inline-flex items-center text-xs font-medium text-fuchsia-700 dark:text-fuchsia-300">Explore<span className="ml-1">→</span></div>
    </div>
  </button>
);

function SkeletonCard() {
  return (
    <div className="animate-pulse rounded-2xl border border-slate-200 dark:border-zinc-800 bg-white/50 dark:bg-zinc-900/50 p-5 h-36" />
  )
}

export default function SyllabusExplorer() {
  const [items, setItems] = useState([]);
  const [query, setQuery] = useState("");
  const [active, setActive] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const load = async () => {
      try {
        setLoading(true);
        const res = await axios.get(`${API}/syllabus`);
        setItems(res.data || []);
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
    if (!q) return items;
    return (items || []).filter(s =>
      s.subject.toLowerCase().includes(q) ||
      (s.summary || "").toLowerCase().includes(q) ||
      (s.content || "").toLowerCase().includes(q)
    );
  }, [items, query]);

  return (
    <div className="min-h-screen bg-gradient-to-b from-white to-slate-50 dark:from-zinc-900 dark:to-black">
      <div className="max-w-6xl mx-auto px-4 py-10">
        <div className="flex items-center justify-between mb-6">
          <h1 className="text-2xl md:text-3xl font-semibold tracking-tight">GATE DSAI Syllabus</h1>
          <div className="text-xs text-slate-500">Tap a card to preview content</div>
        </div>

        <div className="mb-8">
          <input
            value={query}
            onChange={e => setQuery(e.target.value)}
            placeholder="Search syllabus..."
            className="w-full rounded-lg border border-slate-300 dark:border-zinc-800 bg-white dark:bg-zinc-900 px-4 py-3 outline-none focus:ring-2 focus:ring-fuchsia-500"
          />
        </div>

        {loading && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {Array.from({ length: 6 }).map((_, i) => <SkeletonCard key={i} />)}
          </div>
        )}
        {error && <div className="text-red-600">{error}</div>}

        {!loading && !error && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {filtered.map((s, i) => (
              <Dialog.Root key={i} open={active?.subject === s.subject} onOpenChange={(o) => !o && setActive(null)}>
                <Dialog.Trigger asChild>
                  <div>
                    <NeonCard title={s.subject} summary={s.summary} onClick={() => setActive(s)} />
                  </div>
                </Dialog.Trigger>
                <Dialog.Portal>
                  <Dialog.Overlay className="fixed inset-0 bg-black/50 data-[state=open]:animate-fade-in" />
                  <Dialog.Content className="fixed left-1/2 top-10 -translate-x-1/2 w-[95vw] max-w-4xl rounded-2xl border border-slate-200 dark:border-zinc-800 bg-white dark:bg-zinc-950 p-6 shadow-xl focus:outline-none data-[state=open]:animate-zoom-in">
                    <div className="flex items-start justify-between">
                      <Dialog.Title className="text-xl font-semibold tracking-tight">{s.subject}</Dialog.Title>
                      <Dialog.Close className="rounded-md border border-slate-200 dark:border-zinc-800 px-2 py-1 text-sm hover:bg-slate-50 dark:hover:bg-zinc-900">Close</Dialog.Close>
                    </div>
                    <div className="mt-4 max-h-[60vh] overflow-y-auto pr-2">
                      <ContentViewer markdown={s.content} />
                    </div>
                  </Dialog.Content>
                </Dialog.Portal>
              </Dialog.Root>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
