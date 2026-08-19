import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import type { ChangeEvent } from "react";
import { useRef, useState } from "react";
import { Link } from "react-router-dom";

import { ApiError } from "@/api/client";
import { importsApi, validationApi } from "@/api/endpoints";
import { EmptyState, ErrorState, Skeleton } from "@/components/States";
import { formatDateTime } from "@/lib/format";
import type { ImportBatchRecord } from "@/types/api";

type UploadState = "idle" | "uploading" | "success" | "rejected" | "error";

export default function Imports() {
  const [state, setState] = useState<UploadState>("idle");
  const [result, setResult] = useState<ImportBatchRecord | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const queryClient = useQueryClient();

  const runsQuery = useQuery({
    queryKey: ["recent-import-runs"],
    queryFn: () => validationApi.listRuns(1, 10),
  });

  const uploadMutation = useMutation({
    mutationFn: (file: File) => importsApi.upload(file),
    onMutate: () => {
      setState("uploading");
      setErrorMessage(null);
    },
    onSuccess: (batch) => {
      setResult(batch);
      setState(batch.status === "COMPLETED" ? "success" : "rejected");
      queryClient.invalidateQueries({ queryKey: ["recent-import-runs"] });
    },
    onError: (err) => {
      setState("error");
      setErrorMessage(err instanceof ApiError ? err.message : "Upload failed unexpectedly.");
    },
  });

  function handleFileSelected(e: ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    // Reset the input value so re-selecting the exact same file (e.g. to retry, or to
    // deliberately trigger the duplicate-file check) still fires a change event next time —
    // browsers don't fire `change` again for an unchanged file input value.
    e.target.value = "";
    if (file) uploadMutation.mutate(file);
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-100">Imports</h1>
        <p className="text-sm text-slate-500">
          Upload a CSV or JSON file of order lines. Files are validated in layers before anything is written to the
          warehouse.
        </p>
      </div>

      <div className="card p-6">
        <div className="mb-4 rounded-lg border border-navy-600 bg-navy-900 p-4 text-xs text-slate-400">
          Required columns: <code className="text-cyan-300">order_number, customer_email, product_sku, region_name,
          order_date, status, quantity, unit_price</code>
        </div>

        <input
          ref={fileInputRef}
          type="file"
          accept=".csv,.json"
          className="hidden"
          onChange={handleFileSelected}
        />
        <button
          className="btn-primary"
          onClick={() => fileInputRef.current?.click()}
          disabled={state === "uploading"}
        >
          {state === "uploading" ? "Uploading & validating…" : "Choose file to import"}
        </button>

        {state === "uploading" && (
          <div className="mt-4 flex items-center gap-2 text-sm text-slate-400">
            <Skeleton className="h-4 w-4 rounded-full" />
            Validating your file against the warehouse…
          </div>
        )}

        {state === "error" && errorMessage && (
          <div className="mt-4 rounded-lg border border-red-500/30 bg-red-500/5 p-3 text-sm text-red-300">
            {errorMessage}
          </div>
        )}

        {result && (state === "success" || state === "rejected") && (
          <div
            className={`mt-4 rounded-lg border p-4 text-sm ${
              state === "success" ? "border-emerald-500/30 bg-emerald-500/5" : "border-amber-500/30 bg-amber-500/5"
            }`}
          >
            <p className={state === "success" ? "text-emerald-300" : "text-amber-300"}>
              {state === "success"
                ? `Import completed: ${result.row_count ?? 0} row(s) processed.`
                : "Import was rejected. Review the validation errors below."}
            </p>
            {result.validation_run_id && (
              <Link
                to={`/data-quality?run_id=${result.validation_run_id}`}
                className="mt-2 inline-block text-xs text-cyan-400 hover:underline"
                onClick={() => queryClient.invalidateQueries({ queryKey: ["validation-runs"] })}
              >
                Open in Data Quality Center →
              </Link>
            )}
          </div>
        )}
      </div>

      <div className="card p-4">
        <h2 className="mb-3 text-sm font-medium text-slate-200">Recent import batches</h2>
        {runsQuery.isLoading && <Skeleton className="h-32 w-full" />}
        {runsQuery.isError && <ErrorState message="Could not load recent imports." />}
        {runsQuery.data && runsQuery.data.items.length === 0 && (
          <EmptyState title="No imports yet" description="Uploaded files will show up here with their validation status." />
        )}
        {runsQuery.data && runsQuery.data.items.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-navy-700 text-xs uppercase text-slate-500">
                  <th className="py-2 pr-4">Status</th>
                  <th className="py-2 pr-4">Total</th>
                  <th className="py-2 pr-4">Accepted</th>
                  <th className="py-2 pr-4">Rejected</th>
                  <th className="py-2 pr-4">Completed</th>
                </tr>
              </thead>
              <tbody>
                {runsQuery.data.items.map((run) => (
                  <tr key={run.id} className="border-b border-navy-800/60">
                    <td className="py-2 pr-4">{run.status}</td>
                    <td className="py-2 pr-4">{run.total_records}</td>
                    <td className="py-2 pr-4 text-emerald-300">{run.accepted_records}</td>
                    <td className="py-2 pr-4 text-red-300">{run.rejected_records}</td>
                    <td className="py-2 pr-4 text-slate-400">{formatDateTime(run.completed_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
