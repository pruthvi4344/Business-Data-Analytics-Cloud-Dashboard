import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";

import { ApiError } from "@/api/client";
import { usersApi } from "@/api/endpoints";
import { EmptyState, ErrorState, Skeleton } from "@/components/States";
import { formatDateTime } from "@/lib/format";
import type { UserRole } from "@/types/api";

const ROLES: UserRole[] = ["ADMIN", "ANALYST", "MANAGER"];

export default function AdminUsers() {
  const queryClient = useQueryClient();
  const usersQuery = useQuery({ queryKey: ["admin-users"], queryFn: () => usersApi.list(1, 50) });

  const [form, setForm] = useState({ email: "", password: "", full_name: "", role: "ANALYST" as UserRole });
  const [formError, setFormError] = useState<string | null>(null);

  const createMutation = useMutation({
    mutationFn: () => usersApi.create(form),
    onSuccess: () => {
      setForm({ email: "", password: "", full_name: "", role: "ANALYST" });
      setFormError(null);
      queryClient.invalidateQueries({ queryKey: ["admin-users"] });
    },
    onError: (err) => setFormError(err instanceof ApiError ? err.message : "Could not create user."),
  });

  const updateMutation = useMutation({
    mutationFn: (vars: { id: string; role?: UserRole; is_active?: boolean }) =>
      usersApi.update(vars.id, { role: vars.role, is_active: vars.is_active }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["admin-users"] }),
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-100">User Administration</h1>
        <p className="text-sm text-slate-500">Manage accounts and role-based access.</p>
      </div>

      <form
        className="card grid gap-3 p-4 md:grid-cols-5"
        onSubmit={(e) => {
          e.preventDefault();
          createMutation.mutate();
        }}
      >
        <div>
          <label className="label" htmlFor="new-user-email">Email</label>
          <input
            id="new-user-email"
            required
            type="email"
            className="input w-full"
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
          />
        </div>
        <div>
          <label className="label" htmlFor="new-user-full-name">Full name</label>
          <input
            id="new-user-full-name"
            required
            className="input w-full"
            value={form.full_name}
            onChange={(e) => setForm({ ...form, full_name: e.target.value })}
          />
        </div>
        <div>
          <label className="label" htmlFor="new-user-password">Password</label>
          <input
            id="new-user-password"
            required
            type="password"
            minLength={8}
            className="input w-full"
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
          />
        </div>
        <div>
          <label className="label" htmlFor="new-user-role">Role</label>
          <select id="new-user-role" className="input w-full" value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value as UserRole })}>
            {ROLES.map((r) => (
              <option key={r} value={r}>
                {r}
              </option>
            ))}
          </select>
        </div>
        <div className="flex items-end">
          <button type="submit" className="btn-primary w-full" disabled={createMutation.isPending}>
            {createMutation.isPending ? "Creating…" : "Add user"}
          </button>
        </div>
        {formError && <p className="md:col-span-5 text-sm text-red-400">{formError}</p>}
      </form>

      {usersQuery.isLoading && <Skeleton className="h-64 w-full" />}
      {usersQuery.isError && <ErrorState message="Could not load users." onRetry={() => usersQuery.refetch()} />}
      {usersQuery.data && usersQuery.data.items.length === 0 && <EmptyState title="No users found" />}

      {usersQuery.data && usersQuery.data.items.length > 0 && (
        <div className="card overflow-x-auto p-4">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-navy-700 text-xs uppercase text-slate-500">
                <th className="py-2 pr-4">Name</th>
                <th className="py-2 pr-4">Email</th>
                <th className="py-2 pr-4">Role</th>
                <th className="py-2 pr-4">Status</th>
                <th className="py-2 pr-4">Last login</th>
                <th className="py-2 pr-4"></th>
              </tr>
            </thead>
            <tbody>
              {usersQuery.data.items.map((u) => (
                <tr key={u.id} className="border-b border-navy-800/60">
                  <td className="py-2 pr-4">{u.full_name}</td>
                  <td className="py-2 pr-4 text-slate-400">{u.email}</td>
                  <td className="py-2 pr-4">
                    <select
                      className="input !py-1 text-xs"
                      value={u.role}
                      onChange={(e) => updateMutation.mutate({ id: u.id, role: e.target.value as UserRole })}
                    >
                      {ROLES.map((r) => (
                        <option key={r} value={r}>
                          {r}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td className="py-2 pr-4">
                    <span className={`rounded px-2 py-0.5 text-xs ${u.is_active ? "bg-emerald-500/10 text-emerald-300" : "bg-slate-500/10 text-slate-400"}`}>
                      {u.is_active ? "Active" : "Inactive"}
                    </span>
                  </td>
                  <td className="py-2 pr-4 text-slate-400">{formatDateTime(u.last_login_at)}</td>
                  <td className="py-2 pr-4">
                    <button
                      className="text-xs text-cyan-400 hover:underline"
                      onClick={() => updateMutation.mutate({ id: u.id, is_active: !u.is_active })}
                    >
                      {u.is_active ? "Deactivate" : "Activate"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
