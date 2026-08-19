import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it } from "vitest";

import { ProtectedRoute } from "@/components/ProtectedRoute";
import { useAuthStore } from "@/store/auth";
import type { CurrentUser } from "@/types/api";

function renderProtected(roles?: Array<"ADMIN" | "ANALYST" | "MANAGER">) {
  return render(
    <MemoryRouter initialEntries={["/dashboard"]}>
      <Routes>
        <Route path="/login" element={<div>Login page</div>} />
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute roles={roles}>
              <div>Protected content</div>
            </ProtectedRoute>
          }
        />
      </Routes>
    </MemoryRouter>
  );
}

const user: CurrentUser = { id: "u1", email: "analyst@demo.dashboard", full_name: "Alex", role: "ANALYST" };

afterEach(() => {
  useAuthStore.getState().clear();
});

describe("ProtectedRoute", () => {
  it("redirects to /login when there is no session", () => {
    useAuthStore.setState({ isHydrating: false, accessToken: null, user: null });
    renderProtected();
    expect(screen.getByText("Login page")).toBeInTheDocument();
  });

  it("renders children once authenticated", () => {
    useAuthStore.setState({ isHydrating: false, accessToken: "token", user });
    renderProtected();
    expect(screen.getByText("Protected content")).toBeInTheDocument();
  });

  it("blocks a role-restricted route for an unauthorized role", () => {
    useAuthStore.setState({ isHydrating: false, accessToken: "token", user });
    renderProtected(["ADMIN"]);
    expect(screen.getByText("Access restricted")).toBeInTheDocument();
  });

  it("allows a role-restricted route for an authorized role", () => {
    useAuthStore.setState({ isHydrating: false, accessToken: "token", user });
    renderProtected(["ADMIN", "ANALYST"]);
    expect(screen.getByText("Protected content")).toBeInTheDocument();
  });
});
