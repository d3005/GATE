import React from "react";
import { Link, NavLink } from "react-router-dom";

export default function SiteHeader() {
  const navLinkClass = ({ isActive }) =>
    "px-3 py-2 rounded-md text-sm font-medium " + (isActive ? "bg-slate-900 text-white dark:bg-white dark:text-black" : "text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white");

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200/70 dark:border-zinc-800/80 backdrop-blur bg-white/70 dark:bg-black/40">
      <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
        <Link to="/" className="font-semibold tracking-tight text-lg">GatePrepHub</Link>
        <nav className="flex items-center gap-2">
          <NavLink to="/" className={navLinkClass} end>Home</NavLink>
          <NavLink to="/syllabus" className={navLinkClass}>Syllabus</NavLink>
          <a href="https://github.com/DS-AI-GATE/dsai-gate" target="_blank" rel="noreferrer" className="px-3 py-2 rounded-md text-sm font-medium text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white">Repo</a>
        </nav>
      </div>
    </header>
  );
}
