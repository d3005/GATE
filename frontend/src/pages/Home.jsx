import React, { useEffect } from "react";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function Home() {
  useEffect(() => {
    const ping = async () => {
      try { await axios.get(`${API}/`); } catch (e) { /* ignore */ }
    };
    ping();
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-b from-white to-slate-50 dark:from-zinc-900 dark:to-black">
      <div className="max-w-6xl mx-auto px-4 py-16">
        <div className="text-center">
          <h1 className="text-3xl md:text-5xl font-semibold tracking-tight">Prepare Smarter for GATE DSAI</h1>
          <p className="mt-4 text-slate-600 dark:text-slate-300 max-w-2xl mx-auto">Explore a structured syllabus, curated resources, and dynamic tooling to accelerate your preparation. Built on top of the community-driven dsai-gate repo.</p>
          <div className="mt-8 flex items-center justify-center gap-3">
            <a href="/syllabus" className="inline-flex items-center justify-center rounded-md bg-black text-white dark:bg-white dark:text-black px-5 py-3 text-sm font-medium hover:opacity-90">Explore Syllabus</a>
            <a href="https://github.com/DS-AI-GATE/dsai-gate" target="_blank" rel="noreferrer" className="inline-flex items-center justify-center rounded-md border border-slate-300 dark:border-zinc-700 px-5 py-3 text-sm font-medium text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-zinc-900">View Source</a>
          </div>
        </div>
        <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-5">
          {[
            { title: "Curated Resources", desc: "Direct links to high-quality content mapped to syllabus topics.", icon: "📚" },
            { title: "Dynamic Search", desc: "Quickly filter subjects, topics and resources as you type.", icon: "🔎" },
            { title: "Extensible", desc: "Easily add practice questions, bookmarks, and AI assistants next.", icon: "⚙️" }
          ].map((f, i) => (
            <div key={i} className="rounded-xl border border-slate-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 p-6 shadow-sm">
              <div className="text-2xl">{f.icon}</div>
              <h3 className="mt-3 text-lg font-semibold">{f.title}</h3>
              <p className="mt-2 text-sm text-slate-600 dark:text-slate-300">{f.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
