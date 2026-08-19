import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import { ApiError } from "@/api/client";
import { authApi } from "@/api/endpoints";
import Login from "@/pages/Login";
import { useAuthStore } from "@/store/auth";

vi.mock("@/api/endpoints", () => ({
  authApi: {
    login: vi.fn(),
    me: vi.fn(),
    logout: vi.fn(),
  },
}));

function renderLogin() {
  return render(
    <MemoryRouter initialEntries={["/login"]}>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/dashboard" element={<div>Dashboard page</div>} />
      </Routes>
    </MemoryRouter>
  );
}

afterEach(() => {
  useAuthStore.getState().clear();
  vi.clearAllMocks();
});

describe("Login page", () => {
  it("signs in and redirects to the dashboard on success", async () => {
    vi.mocked(authApi.login).mockResolvedValue({
      access_token: "access-123",
      refresh_token: "refresh-123",
      token_type: "bearer",
    });
    vi.mocked(authApi.me).mockResolvedValue({
      id: "u1",
      email: "admin@demo.dashboard",
      full_name: "Ada Admin",
      role: "ADMIN",
    });

    renderLogin();

    fireEvent.change(screen.getByLabelText("Email"), { target: { value: "admin@demo.dashboard" } });
    fireEvent.change(screen.getByLabelText("Password"), { target: { value: "DemoPass123!" } });
    fireEvent.click(screen.getByRole("button", { name: "Sign in" }));

    await waitFor(() => expect(screen.getByText("Dashboard page")).toBeInTheDocument());
    expect(useAuthStore.getState().user?.email).toBe("admin@demo.dashboard");
  });

  it("shows an error message when credentials are invalid", async () => {
    vi.mocked(authApi.login).mockRejectedValue(new ApiError(401, "authentication_failed", "Invalid email or password"));

    renderLogin();

    fireEvent.change(screen.getByLabelText("Email"), { target: { value: "wrong@demo.dashboard" } });
    fireEvent.change(screen.getByLabelText("Password"), { target: { value: "wrong" } });
    fireEvent.click(screen.getByRole("button", { name: "Sign in" }));

    await waitFor(() => expect(screen.getByRole("alert")).toHaveTextContent("Invalid email or password"));
    expect(useAuthStore.getState().user).toBeNull();
  });

  it("fills the form when a demo account is clicked", () => {
    renderLogin();
    fireEvent.click(screen.getByText("admin@demo.dashboard"));
    expect(screen.getByLabelText("Email")).toHaveValue("admin@demo.dashboard");
    expect(screen.getByLabelText("Password")).toHaveValue("DemoPass123!");
  });
});
