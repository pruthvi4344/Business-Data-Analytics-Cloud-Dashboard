import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useSearchParams } from "react-router-dom";

import { validationApi } from "@/api/endpoints";
import { EmptyState, ErrorState, Skeleton } from "@/components/States";
import { formatDateTime, formatPercent } from "@/lib/format";
import type { ValidationRunStatus } from "@/types/api";

const STATUS_STYLES: Record<ValidationRunStatus, string> = {
  PASSED: "bg-emerald-500/10 text-emerald-300",
  PASSED_WITH_WARNINGS: "bg-amber-500/10 text-amber-300",
  FAILED: "bg-red-500/10 text-red-300",
  RUNNING: "bg-slate-500/10 text-slate-300",
};

export default function DataQuality() {
  const [searchParams] = useSearchParams();
  // Supports deep-linking straight to a run's errors, e.g. from the Imports page after an
  // upload completes (?run_id=...), so that handoff doesn't just land on an empty runs list.
  const [selectedRunId, setSelectedRunId] = useState<string | null>(searchParams.get("run_id"));

  const runsQuery = useQuery({
    queryKey: ["validation-runs"],
    queryFn: () => validationApi.listRuns(1, 20),
  });

  const errorsQuery = useQuery({
    queryKey: ["validation-errors", selectedRunId],
    queryFn: () => validationApi.listErrors(selectedRunId!, 1, 100),
    enabled: !!selectedRunId,
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-100">Data Quality Center</h1>
        <p className="text-sm text-slate-500">Review every ingestion run and drill into individual row failures.</p>
      </div>

      {runsQuery.isLoading && <Skeleton className="h-64 w-full" />}
      {runsQuery.isError && <ErrorState message="Could not load validation runs." onRetry={() => runsQuery.refetch()} />}
      {runsQuery.data && runsQuery.data.items.length === 0 && (
        <EmptyState title="No validation runs yet" description="Import a dataset to see quality results here." />
      )}

      {runsQuery.data && runsQuery.data.items.length > 0 && (
        <div className="card overflow-x-auto p-4">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-navy-700 text-xs uppercase text-slate-500">
                <th className="py-2 pr-4">Status</th>
                <th className="py-2 pr-4">Total</th>
                <th className="py-2 pr-4">Accepted</th>
                <th className="py-2 pr-4">Rejected</th>
                <th className="py-2 pr-4">Warnings</th>
                <th className="py-2 pr-4">Quality rate</th>
                <th className="py-2 pr-4">Completed</th>
                <th className="py-2 pr-4"></th>
              </tr>
            </thead>
            <tbody>
              {runsQuery.data.items.map((run) => (
                <tr key={run.id} className="border-b border-navy-800/60">
                  <td className="py-2 pr-4">
                    <span className={`rounded px-2 py-0.5 text-xs ${STATUS_STYLES[run.status]}`}>{run.status}</span>
                  </td>
                  <td className="py-2 pr-4">{run.total_records}</td>
                  <td className="py-2 pr-4 text-emerald-300">{run.accepted_records}</td>
                  <td className="py-2 pr-4 text-red-300">{run.rejected_records}</td>
                  <td className="py-2 pr-4 text-amber-300">{run.warning_count}</td>
                  <td className="py-2 pr-4">{formatPercent(run.quality_rate)}</td>
                  <td className="py-2 pr-4 text-slate-400">{formatDateTime(run.completed_at)}</td>
                  <td className="py-2 pr-4">
                    {run.rejected_records + run.warning_count > 0 && (
                      <button className="text-xs text-cyan-400 hover:underline" onClick={() => setSelectedRunId(run.id)}>
                        View errors
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {selectedRunId && (
        <div className="card p-4">
          <div className="mb-3 flex items-center justify-between">
            <h2 className="text-sm font-medium text-slate-200">Row-level errors</h2>
            <button className="text-xs text-slate-500 hover:text-slate-300" onClick={() => setSelectedRunId(null)}>
              Close ✕
            </button>
          </div>
          {errorsQuery.isLoading && <Skeleton className="h-48 w-full" />}
          {errorsQuery.isError && <ErrorState message="Could not load validation errors." />}
          {errorsQuery.data && errorsQuery.data.items.length === 0 && (
            <EmptyState title="No row errors recorded" />
          )}
          {errorsQuery.data && errorsQuery.data.items.length > 0 && (
            <div className="max-h-96 overflow-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="sticky top-0 border-b border-navy-700 bg-navy-800 text-xs uppercase text-slate-500">
                    <th className="py-2 pr-4">Row</th>
                    <th className="py-2 pr-4">Field</th>
                    <th className="py-2 pr-4">Rule</th>
                    <th className="py-2 pr-4">Severity</th>
                    <th className="py-2 pr-4">Message</th>
                  </tr>
                </thead>
                <tbody>
                  {errorsQuery.data.items.map((e) => (
                    <tr key={e.id} className="border-b border-navy-800/60">
                      <td className="py-2 pr-4 font-mono text-xs">{e.row_number}</td>
                      <td className="py-2 pr-4 text-slate-400">{e.field ?? "—"}</td>
                      <td className="py-2 pr-4 font-mono text-xs text-cyan-300">{e.rule_code}</td>
                      <td className="py-2 pr-4">
                        <span
                          className={`rounded px-2 py-0.5 text-xs ${
                            e.severity === "CRITICAL" ? "bg-red-500/10 text-red-300" : "bg-amber-500/10 text-amber-300"
                          }`}
                        >
                          {e.severity}
                        </span>
                      </td>
                      <td className="py-2 pr-4 text-slate-300">{e.message}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
