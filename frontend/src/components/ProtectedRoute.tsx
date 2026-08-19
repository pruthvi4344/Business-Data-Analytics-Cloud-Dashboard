import type { ReactNode } from "react";
import { Navigate, useLocation } from "react-router-dom";

import { useAuthStore } from "@/store/auth";
import type { UserRole } from "@/types/api";

interface Props {
  children: ReactNode;
  roles?: UserRole[];
}

export function ProtectedRoute({ children, roles }: Props) {
  const { accessToken, user, isHydrating } = useAuthStore();
  const location = useLocation();

  if (isHydrating) {
    return <div className="flex h-screen items-center justify-center text-sm text-slate-400">Loading…</div>;
  }

  if (!accessToken || !user) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  if (roles && !roles.includes(user.role)) {
    return (
      <div className="flex h-[60vh] flex-col items-center justify-center gap-2 text-center">
        <h2 className="text-lg font-semibold text-slate-100">Access restricted</h2>
        <p className="text-sm text-slate-400">Your role ({user.role}) doesn't have permission to view this page.</p>
      </div>
    );
  }

  return <>{children}</>;
}
