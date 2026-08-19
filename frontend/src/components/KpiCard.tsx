import { useState } from "react";

import { MetricDefinitionDrawer } from "@/components/MetricDefinitionDrawer";
import { formatKpiValue } from "@/lib/format";
import type { KPIValue } from "@/types/api";

export function KpiCard({ kpi }: { kpi: KPIValue }) {
  const [open, setOpen] = useState(false);

  return (
    <>
      <button
        className="card flex w-full flex-col gap-1 p-4 text-left transition hover:border-cyan-500/50"
        onClick={() => setOpen(true)}
      >
        <div className="flex items-center justify-between">
          <span className="text-xs font-medium uppercase tracking-wide text-slate-500">{kpi.label}</span>
          <span className="text-slate-600" aria-hidden>
            ⓘ
          </span>
        </div>
        <span className="text-2xl font-semibold text-slate-100">{formatKpiValue(kpi.value, kpi.unit)}</span>
        {kpi.period_start && kpi.period_end && (
          <span className="text-[11px] text-slate-500">
            {kpi.period_start} → {kpi.period_end}
          </span>
        )}
      </button>
      {open && <MetricDefinitionDrawer metric={kpi} onClose={() => setOpen(false)} />}
    </>
  );
}
