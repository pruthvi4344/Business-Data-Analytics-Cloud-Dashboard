import type { ChangeEvent } from "react";
import { useState } from "react";

import { buildDownloadUrl } from "@/api/client";
import { useAuthStore } from "@/store/auth";
import type { OrderStatus } from "@/types/api";

type ExportState = "idle" | "building" | "success" | "error";

const STATUSES: OrderStatus[] = ["PENDING", "CONFIRMED", "SHIPPED", "DELIVERED", "CANCELLED"];

export default function Reports() {
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [status, setStatus] = useState<OrderStatus | "">("");
  const [state, setState] = useState<ExportState>("idle");
  const accessToken = useAuthStore((s) => s.accessToken);

  function handleStatusChange(e: ChangeEvent<HTMLSelectElement>) {
    setStatus(e.target.value as OrderStatus | "");
    setState("idle");
  }

  async function handleExport() {
    setState("building");
    try {
      const url = buildDownloadUrl("/reports/export", {
        date_from: dateFrom || undefined,
        date_to: dateTo || undefined,
        status: status || undefined,
      });
      const response = await fetch(url, {
        headers: accessToken ? { Authorization: `Bearer ${accessToken}` } : undefined,
      });
      if (!response.ok) throw new Error("Export failed");

      const blob = await response.blob();
      const objectUrl = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = objectUrl;
      link.download = `sales-report-${new Date().toISOString().slice(0, 10)}.csv`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(objectUrl);
      setState("success");
    } catch {
      setState("error");
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-100">Reports</h1>
        <p className="text-sm text-slate-500">Generate a CSV export of orders matching your filters.</p>
      </div>

      <div className="card space-y-4 p-6">
        <div className="flex flex-wrap items-end gap-3">
          <div>
            <label className="label" htmlFor="report-date-from">From</label>
            <input id="report-date-from" type="date" className="input" value={dateFrom} onChange={(e) => setDateFrom(e.target.value)} />
          </div>
          <div>
            <label className="label" htmlFor="report-date-to">To</label>
            <input id="report-date-to" type="date" className="input" value={dateTo} onChange={(e) => setDateTo(e.target.value)} />
          </div>
          <div>
            <label className="label" htmlFor="report-status">Status</label>
            <select id="report-status" className="input" value={status} onChange={handleStatusChange}>
              <option value="">All statuses</option>
              {STATUSES.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>
          </div>
        </div>

        <button className="btn-primary" onClick={handleExport} disabled={state === "building"}>
          {state === "building" ? "Building report…" : "Export CSV"}
        </button>

        {state === "success" && <p className="text-sm text-emerald-400">Report downloaded successfully.</p>}
        {state === "error" && <p className="text-sm text-red-400">Could not build the report. Please try again.</p>}
      </div>
    </div>
  );
}
