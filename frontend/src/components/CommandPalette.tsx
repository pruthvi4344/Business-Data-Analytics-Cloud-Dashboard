import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";

import { useAuthStore } from "@/store/auth";

interface Command {
  label: string;
  path: string;
  roles?: string[];
}

const COMMANDS: Command[] = [
  { label: "Dashboard", path: "/dashboard" },
  { label: "Analytics", path: "/analytics" },
  { label: "Data Quality", path: "/data-quality" },
  { label: "Imports", path: "/imports", roles: ["ADMIN", "ANALYST"] },
  { label: "Reports", path: "/reports" },
  { label: "Admin · Users", path: "/admin/users", roles: ["ADMIN"] },
  { label: "Profile", path: "/profile" },
];

export function CommandPalette() {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const navigate = useNavigate();
  const role = useAuthStore((s) => s.user?.role);

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setOpen((v) => !v);
      }
      if (e.key === "Escape") setOpen(false);
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, []);

  const results = useMemo(() => {
    return COMMANDS.filter((c) => !c.roles || (role && c.roles.includes(role))).filter((c) =>
      c.label.toLowerCase().includes(query.toLowerCase())
    );
  }, [query, role]);

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-start justify-center bg-black/60 pt-32"
      onClick={() => setOpen(false)}
      role="presentation"
    >
      <div
        className="w-full max-w-lg overflow-hidden rounded-xl border border-navy-600 bg-navy-800 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-label="Command palette"
      >
        <input
          autoFocus
          className="w-full border-b border-navy-600 bg-transparent px-4 py-3 text-sm text-slate-100 placeholder:text-slate-500 focus:outline-none"
          placeholder="Jump to…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <ul className="max-h-72 overflow-y-auto py-1">
          {results.length === 0 && <li className="px-4 py-3 text-sm text-slate-500">No matches</li>}
          {results.map((c) => (
            <li key={c.path}>
              <button
                className="block w-full px-4 py-2 text-left text-sm text-slate-200 hover:bg-navy-700"
                onClick={() => {
                  navigate(c.path);
                  setOpen(false);
                  setQuery("");
                }}
              >
                {c.label}
              </button>
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}
