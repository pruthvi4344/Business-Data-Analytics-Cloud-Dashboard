import { useQuery } from "@tanstack/react-query";
import { useMemo } from "react";
import { useSearchParams } from "react-router-dom";

import { customersApi, kpiApi, salesApi } from "@/api/endpoints";
import { KpiCard } from "@/components/KpiCard";
import { Pagination } from "@/components/Pagination";
import { EmptyState, ErrorState, Skeleton } from "@/components/States";
import { formatCurrency, formatDate } from "@/lib/format";
import type { CustomerSegment, OrderStatus } from "@/types/api";

const STATUSES: OrderStatus[] = ["PENDING", "CONFIRMED", "SHIPPED", "DELIVERED", "CANCELLED"];
const SEGMENTS: CustomerSegment[] = ["SMB", "MID_MARKET", "ENTERPRISE"];

export default function Analytics() {
  const [params, setParams] = useSearchParams();

  const filters = {
    date_from: params.get("date_from") ?? "",
    date_to: params.get("date_to") ?? "",
    region_id: params.get("region_id") ?? "",
    segment: (params.get("segment") as CustomerSegment) || undefined,
    status: (params.get("status") as OrderStatus) || undefined,
    page: Number(params.get("page") ?? "1"),
  };

  function updateFilter(key: string, value: string) {
    const next = new URLSearchParams(params);
    if (value) next.set(key, value);
    else next.delete(key);
    if (key !== "page") next.delete("page");
    setParams(next);
  }

  const regionsQuery = useQuery({
    queryKey: ["region-options"],
    queryFn: () => customersApi.list({ page: 1 }),
  });

  const regionOptions = useMemo(() => {
    const items = regionsQuery.data?.items ?? [];
    const map = new Map<string, string>();
    for (const c of items) map.set(c.region_id, c.region_name);
    return Array.from(map.entries());
  }, [regionsQuery.data]);

  const summaryQuery = useQuery({
    queryKey: ["analytics-summary", filters.date_from, filters.date_to, filters.region_id, filters.segment],
    queryFn: () =>
      kpiApi.summary({
        date_from: filters.date_from || undefined,
        date_to: filters.date_to || undefined,
        region_id: filters.region_id || undefined,
        segment: filters.segment,
      }),
  });

  const salesQuery = useQuery({
    queryKey: ["analytics-sales", filters],
    queryFn: () =>
      salesApi.list({
        date_from: filters.date_from || undefined,
        date_to: filters.date_to || undefined,
        region_id: filters.region_id || undefined,
        status: filters.status,
        page: filters.page,
        page_size: 20,
      }),
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-semibold text-slate-100">Analytics</h1>
        <p className="text-sm text-slate-500">Explore KPIs and orders with shareable, URL-synced filters.</p>
      </div>

      <div className="card flex flex-wrap items-end gap-3 p-4">
        <div>
          <label className="label" htmlFor="filter-date-from">From</label>
          <input id="filter-date-from" type="date" className="input" value={filters.date_from} onChange={(e) => updateFilter("date_from", e.target.value)} />
        </div>
        <div>
          <label className="label" htmlFor="filter-date-to">To</label>
          <input id="filter-date-to" type="date" className="input" value={filters.date_to} onChange={(e) => updateFilter("date_to", e.target.value)} />
        </div>
        <div>
          <label className="label" htmlFor="filter-region">Region</label>
          <select id="filter-region" className="input" value={filters.region_id} onChange={(e) => updateFilter("region_id", e.target.value)}>
            <option value="">All regions</option>
            {regionOptions.map(([id, name]) => (
              <option key={id} value={id}>
                {name}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="label" htmlFor="filter-segment">Segment</label>
          <select id="filter-segment" className="input" value={filters.segment ?? ""} onChange={(e) => updateFilter("segment", e.target.value)}>
            <option value="">All segments</option>
            {SEGMENTS.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="label" htmlFor="filter-status">Order status</label>
          <select id="filter-status" className="input" value={filters.status ?? ""} onChange={(e) => updateFilter("status", e.target.value)}>
            <option value="">All statuses</option>
            {STATUSES.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
        </div>
        <button className="btn-secondary !py-2 text-xs" onClick={() => setParams(new URLSearchParams())}>
          Clear filters
        </button>
      </div>

      {summaryQuery.isLoading && (
        <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <Skeleton key={i} className="h-24" />
          ))}
        </div>
      )}
      {summaryQuery.data && (
        <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
          <KpiCard kpi={summaryQuery.data.revenue} />
          <KpiCard kpi={summaryQuery.data.orders} />
          <KpiCard kpi={summaryQuery.data.aov} />
          <KpiCard kpi={summaryQuery.data.customers} />
        </div>
      )}

      <div className="card p-4">
        <h2 className="mb-3 text-sm font-medium text-slate-200">Matching orders</h2>
        {salesQuery.isLoading && <Skeleton className="h-64 w-full" />}
        {salesQuery.isError && <ErrorState message="Could not load orders." onRetry={() => salesQuery.refetch()} />}
        {salesQuery.data && salesQuery.data.items.length === 0 && (
          <EmptyState title="No results" description="No orders match the current filters. Try widening your search." />
        )}
        {salesQuery.data && salesQuery.data.items.length > 0 && (
          <>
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
            <Pagination
              page={salesQuery.data.page}
              pages={salesQuery.data.pages}
              total={salesQuery.data.total}
              onPageChange={(p) => updateFilter("page", String(p))}
            />
          </>
        )}
      </div>
    </div>
  );
}
