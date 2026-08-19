import { useQuery } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { customersApi, kpiApi, salesApi, validationApi } from "@/api/endpoints";
import { KpiCard } from "@/components/KpiCard";
import { EmptyState, ErrorState, Skeleton } from "@/components/States";
import { formatCurrency, formatDate, formatDateTime, formatPercent } from "@/lib/format";

function todayIso() {
  return new Date().toISOString().slice(0, 10);
}
function daysAgoIso(days: number) {
  const d = new Date();
  d.setDate(d.getDate() - days);
  return d.toISOString().slice(0, 10);
}

export default function Dashboard() {
  const [dateFrom, setDateFrom] = useState(daysAgoIso(89));
  const [dateTo, setDateTo] = useState(todayIso());

  const summaryQuery = useQuery({
    queryKey: ["kpi-summary", dateFrom, dateTo],
    queryFn: () => kpiApi.summary({ date_from: dateFrom, date_to: dateTo }),
  });

  const trendsQuery = useQuery({
    queryKey: ["kpi-trends", dateFrom, dateTo],
    queryFn: () => kpiApi.trends({ date_from: dateFrom, date_to: dateTo, granularity: "month" }),
  });

  const customersQuery = useQuery({
    queryKey: ["customers-breakdown"],
    queryFn: () => customersApi.list({ page: 1 }),
  });

  const qualityQuery = useQuery({
    queryKey: ["latest-validation-run"],
    queryFn: () => validationApi.listRuns(1, 1),
  });

  const salesQuery = useQuery({
    queryKey: ["recent-sales", dateFrom, dateTo],
    queryFn: () => salesApi.list({ date_from: dateFrom, date_to: dateTo, page: 1, page_size: 8 }),
  });

  const regionBreakdown = useMemo(() => {
    const items = customersQuery.data?.items ?? [];
    const counts = new Map<string, number>();
    for (const c of items) counts.set(c.region_name, (counts.get(c.region_name) ?? 0) + 1);
    return Array.from(counts.entries()).map(([name, value]) => ({ name, value }));
  }, [customersQuery.data]);

  const segmentBreakdown = useMemo(() => {
    const items = customersQuery.data?.items ?? [];
    const counts = new Map<string, number>();
    for (const c of items) counts.set(c.segment, (counts.get(c.segment) ?? 0) + 1);
    return Array.from(counts.entries()).map(([name, value]) => ({ name, value }));
  }, [customersQuery.data]);

  const latestRun = qualityQuery.data?.items[0];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold text-slate-100">Executive Dashboard</h1>
          <p className="text-sm text-slate-500">
            Refreshed {formatDateTime(new Date().toISOString())} · synthetic B2B sales data
          </p>
        </div>
        <div className="flex items-end gap-2">
          <div>
            <label className="label" htmlFor="date-from">From</label>
            <input id="date-from" type="date" className="input" value={dateFrom} onChange={(e) => setDateFrom(e.target.value)} />
          </div>
          <div>
            <label className="label" htmlFor="date-to">To</label>
            <input id="date-to" type="date" className="input" value={dateTo} onChange={(e) => setDateTo(e.target.value)} />
          </div>
        </div>
      </div>

      {/* KPI row */}
      {summaryQuery.isLoading && (
        <div className="grid grid-cols-2 gap-4 md:grid-cols-3 lg:grid-cols-6">
          {Array.from({ length: 6 }).map((_, i) => (
            <Skeleton key={i} className="h-24" />
          ))}
        </div>
      )}
      {summaryQuery.isError && (
        <ErrorState message="Could not load KPI summary." onRetry={() => summaryQuery.refetch()} />
      )}
      {summaryQuery.data && (
        <div className="grid grid-cols-2 gap-4 md:grid-cols-3 lg:grid-cols-6">
          <KpiCard kpi={summaryQuery.data.revenue} />
          <KpiCard kpi={summaryQuery.data.orders} />
          <KpiCard kpi={summaryQuery.data.aov} />
          <KpiCard kpi={summaryQuery.data.customers} />
          <KpiCard kpi={summaryQuery.data.target_attainment} />
          <KpiCard kpi={summaryQuery.data.revenue_growth} />
        </div>
      )}

      {/* Trend row */}
      <div className="card p-4">
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-sm font-medium text-slate-200">Revenue &amp; order trend</h2>
          <Link
            to={`/analytics?date_from=${dateFrom}&date_to=${dateTo}`}
            className="text-xs text-cyan-400 hover:underline"
          >
            Drill into records →
          </Link>
        </div>
        {trendsQuery.isLoading && <Skeleton className="h-64 w-full" />}
        {trendsQuery.isError && <ErrorState message="Could not load trend data." onRetry={() => trendsQuery.refetch()} />}
        {trendsQuery.data && trendsQuery.data.points.length === 0 && (
          <EmptyState title="No trend data" description="No orders fall within the selected date range." />
        )}
        {trendsQuery.data && trendsQuery.data.points.length > 0 && (
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={trendsQuery.data.points}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1a2540" />
              <XAxis dataKey="period" stroke="#64748b" fontSize={12} />
              <YAxis stroke="#64748b" fontSize={12} tickFormatter={(v) => formatCurrency(v)} width={80} />
              <Tooltip
                contentStyle={{ background: "#121a2e", border: "1px solid #243055", borderRadius: 8 }}
                formatter={(value: number) => formatCurrency(value)}
              />
              <Line type="monotone" dataKey="revenue" stroke="#38e2e0" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        )}
      </div>

      {/* Breakdown row */}
      <div className="grid gap-4 md:grid-cols-2">
        <div className="card p-4">
          <h2 className="mb-3 text-sm font-medium text-slate-200">Customers by region</h2>
          {customersQuery.isLoading && <Skeleton className="h-48 w-full" />}
          {regionBreakdown.length > 0 && (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={regionBreakdown}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1a2540" />
                <XAxis dataKey="name" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} />
                <Tooltip contentStyle={{ background: "#121a2e", border: "1px solid #243055", borderRadius: 8 }} />
                <Bar dataKey="value" fill="#22c4d4" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>
        <div className="card p-4">
          <h2 className="mb-3 text-sm font-medium text-slate-200">Customers by segment</h2>
          {customersQuery.isLoading && <Skeleton className="h-48 w-full" />}
          {segmentBreakdown.length > 0 && (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={segmentBreakdown}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1a2540" />
                <XAxis dataKey="name" stroke="#64748b" fontSize={11} />
                <YAxis stroke="#64748b" fontSize={11} />
                <Tooltip contentStyle={{ background: "#121a2e", border: "1px solid #243055", borderRadius: 8 }} />
                <Bar dataKey="value" fill="#159fb0" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>

      {/* Quality strip */}
      <div className="card flex flex-wrap items-center justify-between gap-4 p-4">
        <div>
          <h2 className="text-sm font-medium text-slate-200">Data quality</h2>
          {qualityQuery.isLoading && <Skeleton className="mt-1 h-4 w-48" />}
          {latestRun ? (
            <p className="text-xs text-slate-500">
              Last import quality score:{" "}
              <span className="font-medium text-slate-300">{formatPercent(latestRun.quality_rate)}</span> ·{" "}
              {formatDateTime(latestRun.completed_at)}
            </p>
          ) : (
            !qualityQuery.isLoading && <p className="text-xs text-slate-500">No imports have run yet.</p>
          )}
        </div>
        <Link to="/data-quality" className="btn-secondary !px-3 !py-1.5 text-xs">
          Open data quality center
        </Link>
      </div>

      {/* Drill-down table */}
      <div className="card p-4">
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-sm font-medium text-slate-200">Recent orders</h2>
          <Link to="/analytics" className="text-xs text-cyan-400 hover:underline">
            View all →
          </Link>
        </div>
        {salesQuery.isLoading && <Skeleton className="h-40 w-full" />}
        {salesQuery.isError && <ErrorState message="Could not load recent orders." onRetry={() => salesQuery.refetch()} />}
        {salesQuery.data && salesQuery.data.items.length === 0 && (
          <EmptyState title="No orders in range" description="Try widening the date range above." />
        )}
        {salesQuery.data && salesQuery.data.items.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-navy-700 text-xs uppercase text-slate-500">
                  <th className="py-2 pr-4">Order</th>
                  <th className="py-2 pr-4">Customer</th>
                  <th className="py-2 pr-4">Region</th>
                  <th className="py-2 pr-4">Date</th>
                  <th className="py-2 pr-4">Status</th>
                  <th className="py-2 pr-4 text-right">Total</th>
                </tr>
              </thead>
              <tbody>
                {salesQuery.data.items.map((o) => (
                  <tr key={o.id} className="border-b border-navy-800/60">
                    <td className="py-2 pr-4 font-mono text-xs text-slate-300">{o.order_number}</td>
                    <td className="py-2 pr-4">{o.customer_name}</td>
                    <td className="py-2 pr-4 text-slate-400">{o.region_name}</td>
                    <td className="py-2 pr-4 text-slate-400">{formatDate(o.order_date)}</td>
                    <td className="py-2 pr-4">
                      <span className="rounded bg-navy-800 px-2 py-0.5 text-xs text-slate-300">{o.status}</span>
                    </td>
                    <td className="py-2 pr-4 text-right text-slate-200">{formatCurrency(o.total_amount)}</td>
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
