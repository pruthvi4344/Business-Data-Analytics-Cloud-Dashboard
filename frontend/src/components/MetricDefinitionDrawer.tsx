import type { KPIValue } from "@/types/api";
import { formatDateTime } from "@/lib/format";

export function MetricDefinitionDrawer({ metric, onClose }: { metric: KPIValue; onClose: () => void }) {
  return (
    <div className="fixed inset-0 z-40 flex justify-end bg-black/50" onClick={onClose} role="presentation">
      <div
        className="h-full w-full max-w-md overflow-y-auto border-l border-navy-600 bg-navy-900 p-6 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-label={`${metric.label} definition`}
      >
        <div className="mb-4 flex items-start justify-between">
          <div>
            <p className="text-xs uppercase tracking-wide text-cyan-400">Metric definition</p>
            <h2 className="text-lg font-semibold text-slate-100">{metric.label}</h2>
          </div>
          <button className="text-slate-500 hover:text-slate-200" onClick={onClose} aria-label="Close">
            ✕
          </button>
        </div>

        <dl className="space-y-4 text-sm">
          <div>
            <dt className="label">Formula</dt>
            <dd className="rounded-lg bg-navy-800 px-3 py-2 font-mono text-xs text-cyan-300">{metric.formula}</dd>
          </div>
          <div>
            <dt className="label">Definition</dt>
            <dd className="text-slate-300">{metric.definition}</dd>
          </div>
          <div>
            <dt className="label">Source tables</dt>
            <dd className="flex flex-wrap gap-1.5">
              {metric.source_tables.map((t) => (
                <span key={t} className="rounded bg-navy-800 px-2 py-0.5 font-mono text-xs text-slate-300">
                  {t}
                </span>
              ))}
            </dd>
          </div>
          <div>
            <dt className="label">Filter behavior</dt>
            <dd>
              <ul className="list-inside list-disc space-y-0.5 text-slate-300">
                {metric.filters.map((f) => (
                  <li key={f}>{f}</li>
                ))}
              </ul>
            </dd>
          </div>
          <div>
            <dt className="label">Null / edge-case behavior</dt>
            <dd className="text-slate-300">{metric.null_behavior}</dd>
          </div>
          <div>
            <dt className="label">Refresh strategy</dt>
            <dd className="text-slate-300">{metric.refresh_strategy}</dd>
          </div>
          <div>
            <dt className="label">Timezone / date semantics</dt>
            <dd className="text-slate-300">{metric.timezone}</dd>
          </div>
          {metric.freshness && (
            <div>
              <dt className="label">Data freshness</dt>
              <dd className="text-slate-300">Last successful run: {formatDateTime(metric.freshness)}</dd>
            </div>
          )}
          {(metric.period_start || metric.period_end) && (
            <div>
              <dt className="label">Current window</dt>
              <dd className="text-slate-300">
                {metric.period_start} → {metric.period_end}
              </dd>
            </div>
          )}
        </dl>
      </div>
    </div>
  );
}
