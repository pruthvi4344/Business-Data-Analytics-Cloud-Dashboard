import type { ReactNode } from "react";
import { Navigate, Route, Routes } from "react-router-dom";

import { ErrorBoundary } from "@/components/ErrorBoundary";
import { Layout } from "@/components/Layout";
import { ProtectedRoute } from "@/components/ProtectedRoute";
import { useAuthHydration } from "@/hooks/useAuthHydration";
import AdminUsers from "@/pages/AdminUsers";
import Analytics from "@/pages/Analytics";
import Dashboard from "@/pages/Dashboard";
import DataQuality from "@/pages/DataQuality";
import Imports from "@/pages/Imports";
import Login from "@/pages/Login";
import Profile from "@/pages/Profile";
import Reports from "@/pages/Reports";

function withLayout(children: ReactNode, roles?: Array<"ADMIN" | "ANALYST" | "MANAGER">) {
  return (
    <ProtectedRoute roles={roles}>
      <Layout>
        <ErrorBoundary>{children}</ErrorBoundary>
      </Layout>
    </ProtectedRoute>
  );
}

export default function App() {
  useAuthHydration();

  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/dashboard" element={withLayout(<Dashboard />)} />
      <Route path="/analytics" element={withLayout(<Analytics />)} />
      <Route path="/data-quality" element={withLayout(<DataQuality />)} />
      <Route path="/imports" element={withLayout(<Imports />, ["ADMIN", "ANALYST"])} />
      <Route path="/reports" element={withLayout(<Reports />)} />
      <Route path="/admin/users" element={withLayout(<AdminUsers />, ["ADMIN"])} />
      <Route path="/profile" element={withLayout(<Profile />)} />
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  );
}
