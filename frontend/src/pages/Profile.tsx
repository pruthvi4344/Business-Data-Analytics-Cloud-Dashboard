import { useMutation, useQuery } from "@tanstack/react-query";
import { useEffect, useState } from "react";

import { ApiError } from "@/api/client";
import { authApi, usersApi } from "@/api/endpoints";
import { ErrorState, Skeleton } from "@/components/States";
import { useAuthStore } from "@/store/auth";

type SaveState = "idle" | "saving" | "saved" | "error";

export default function Profile() {
  const meQuery = useQuery({ queryKey: ["profile-me"], queryFn: () => authApi.me() });
  const [fullName, setFullName] = useState("");
  const [saveState, setSaveState] = useState<SaveState>("idle");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (meQuery.data) setFullName(meQuery.data.full_name);
  }, [meQuery.data]);

  const saveMutation = useMutation({
    mutationFn: () => usersApi.update(meQuery.data!.id, { full_name: fullName }),
    onMutate: () => setSaveState("saving"),
    onSuccess: () => setSaveState("saved"),
    onError: (err) => {
      setSaveState("error");
      setError(err instanceof ApiError ? err.message : "Could not save changes.");
    },
  });

  const isAdmin = useAuthStore((s) => s.user?.role) === "ADMIN";

  if (meQuery.isLoading) {
    return (
      <div className="max-w-lg space-y-3">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-40 w-full" />
      </div>
    );
  }

  if (meQuery.isError || !meQuery.data) {
    return <ErrorState message="Could not load your profile." onRetry={() => meQuery.refetch()} />;
  }

  return (
    <div className="max-w-lg space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-100">Profile</h1>
        <p className="text-sm text-slate-500">Your account details for this workspace.</p>
      </div>

      <div className="card space-y-4 p-6">
        <div>
          <label className="label">Email</label>
          <p className="text-sm text-slate-200">{meQuery.data.email}</p>
        </div>
        <div>
          <label className="label">Role</label>
          <p className="text-sm text-slate-200">{meQuery.data.role}</p>
        </div>
        <div>
          <label className="label" htmlFor="full-name">
            Full name
          </label>
          {isAdmin ? (
            <input
              id="full-name"
              className="input w-full"
              value={fullName}
              onChange={(e) => {
                setFullName(e.target.value);
                setSaveState("idle");
              }}
            />
          ) : (
            <p className="text-sm text-slate-200">{fullName}</p>
          )}
        </div>

        {isAdmin && (
          <button
            className="btn-primary"
            onClick={() => saveMutation.mutate()}
            disabled={saveState === "saving" || fullName === meQuery.data.full_name}
          >
            {saveState === "saving" ? "Saving…" : "Save changes"}
          </button>
        )}
        {saveState === "saved" && <p className="text-sm text-emerald-400">Saved.</p>}
        {saveState === "error" && error && <p className="text-sm text-red-400">{error}</p>}
        {!isAdmin && (
          <p className="text-xs text-slate-500">
            Only administrators can edit profile details in this demo. Ask an admin to update your name or role.
          </p>
        )}
      </div>
    </div>
  );
}
