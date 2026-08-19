// Performance experiment workload (spec §09): repeatedly requests /kpis/summary over the full
// seeded date range, the single most expensive read on the dashboard (it aggregates order_items
// across the whole orders table plus a customer join for segment filtering).
//
// Usage:
//   k6 run -e BASE_URL=http://localhost:8000 -e EMAIL=admin@demo.dashboard -e PASSWORD=DemoPass123! load-tests/kpi_summary_workload.js
//
// Record the p50/p95/p99 from the summary k6 prints, then repeat identically after the indexing
// change under test and compare — see docs/benchmark.md for the actual recorded run.

import http from "k6/http";
import { check, sleep } from "k6";

const BASE_URL = __ENV.BASE_URL || "http://localhost:8000";
const EMAIL = __ENV.EMAIL || "admin@demo.dashboard";
const PASSWORD = __ENV.PASSWORD || "DemoPass123!";

export const options = {
  scenarios: {
    kpi_summary: {
      executor: "constant-vus",
      vus: 10,
      duration: "30s",
    },
  },
  thresholds: {
    http_req_duration: ["p(95)<1000"],
  },
};

export function setup() {
  const res = http.post(
    `${BASE_URL}/auth/login`,
    JSON.stringify({ email: EMAIL, password: PASSWORD }),
    { headers: { "Content-Type": "application/json" } }
  );
  check(res, { "login succeeded": (r) => r.status === 200 });
  return { token: res.json("access_token") };
}

export default function (data) {
  const res = http.get(`${BASE_URL}/kpis/summary?date_from=2024-01-01&date_to=2026-12-31`, {
    headers: { Authorization: `Bearer ${data.token}` },
  });
  check(res, { "status is 200": (r) => r.status === 200 });
  sleep(0.2);
}
