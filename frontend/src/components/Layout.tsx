import type { ReactNode } from "react";
import { NavLink, useNavigate } from "react-router-dom";

import { authApi } from "@/api/endpoints";
import { CommandPalette } from "@/components/CommandPalette";
import { DemoBanner } from "@/components/DemoBanner";
import { useAuthStore } from "@/store/auth";
import type { UserRole } from "@/types/api";

interface NavItem {
  label: string;
  path: string;
  roles?: UserRole[];
}

const NAV_ITEMS: NavItem[] = [
  { label: "Dashboard", path: "/dashboard" },
  { label: "Analytics", path: "/analytics" },
  { label: "Data Quality", path: "/data-quality" },
  { label: "Imports", path: "/imports", roles: ["ADMIN", "ANALYST"] },
  { label: "Reports", path: "/reports" },
  { label: "Admin · Users", path: "/admin/users", roles: ["ADMIN"] },
];

export function Layout({ children }: { children: ReactNode }) {
  const { user, clear } = useAuthStore();
  const navigate = useNavigate();

  async function handleLogout() {
    try {
      await authApi.logout();
    } catch {
      // best-effort; clear local session regardless
    }
    clear();
    navigate("/login");
  }

  return (
    <div className="flex min-h-screen flex-col">
      <DemoBanner />
      <CommandPalette />
      <div className="flex flex-1">
        <aside className="hidden w-56 shrink-0 border-r border-navy-700 bg-navy-900/60 md:block">
          <div className="px-5 py-5">
            <div className="text-sm font-semibold tracking-wide text-slate-100">Analytics Dashboard</div>
            <div className="text-xs text-slate-500">B2B Sales Operations</div>
          </div>
          <nav className="flex flex-col gap-1 px-3">
            {NAV_ITEMS.filter((item) => !item.roles || (user && item.roles.includes(user.role))).map((item) => (
              <NavLink
                key={item.path}
                to={item.path}
                className={({ isActive }) =>
                  `rounded-lg px-3 py-2 text-sm transition ${
                    isActive
                      ? "bg-cyan-500/10 text-cyan-300"
                      : "text-slate-400 hover:bg-navy-800 hover:text-slate-200"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
        </aside>

        <div className="flex flex-1 flex-col">
          <header className="flex items-center justify-between border-b border-navy-700 bg-navy-900/40 px-6 py-3">
            <button
              className="rounded-lg border border-navy-600 px-3 py-1.5 text-xs text-slate-400 hover:border-cyan-500/60"
              onClick={() => window.dispatchEvent(new KeyboardEvent("keydown", { key: "k", ctrlKey: true }))}
            >
              ⌘K Search
            </button>
            <div className="flex items-center gap-3">
              <NavLink to="/profile" className="text-sm text-slate-300 hover:text-cyan-300">
                {user?.full_name}{" "}
                <span className="ml-1 rounded bg-navy-800 px-1.5 py-0.5 text-[10px] uppercase text-slate-500">
                  {user?.role}
                </span>
              </NavLink>
              <button className="btn-secondary !px-3 !py-1.5 text-xs" onClick={handleLogout}>
                Logout
              </button>
            </div>
          </header>
          <main className="flex-1 p-6">{children}</main>
        </div>
      </div>
    </div>
  );
}
