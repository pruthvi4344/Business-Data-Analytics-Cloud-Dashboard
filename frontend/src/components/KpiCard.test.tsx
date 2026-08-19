import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { KpiCard } from "@/components/KpiCard";
import type { KPIValue } from "@/types/api";

const kpi: KPIValue = {
  metric: "revenue",
  label: "Revenue",
  value: 12345,
  unit: "currency",
  period_start: "2026-01-01",
  period_end: "2026-01-31",
  formula: "SUM(order_items.quantity * order_items.unit_price)",
  definition: "Total revenue recognized across eligible orders.",
  source_tables: ["orders", "order_items"],
  filters: ["date range (order_date)"],
  null_behavior: "Orders with no line items contribute 0 to the sum.",
  refresh_strategy: "Computed on demand.",
  timezone: "UTC",
  freshness: null,
};

describe("KpiCard", () => {
  it("renders the formatted value and label", () => {
    render(<KpiCard kpi={kpi} />);
    expect(screen.getByText("Revenue")).toBeInTheDocument();
    expect(screen.getByText("$12,345")).toBeInTheDocument();
  });

  it("opens the metric definition drawer when clicked", () => {
    render(<KpiCard kpi={kpi} />);
    expect(screen.queryByText("Metric definition")).not.toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: /Revenue/ }));

    expect(screen.getByText("Metric definition")).toBeInTheDocument();
    expect(screen.getByText(kpi.formula)).toBeInTheDocument();
    expect(screen.getByText("orders")).toBeInTheDocument();
  });

  it("closes the drawer when the close button is clicked", () => {
    render(<KpiCard kpi={kpi} />);
    fireEvent.click(screen.getByRole("button", { name: /Revenue/ }));
    fireEvent.click(screen.getByRole("button", { name: "Close" }));
    expect(screen.queryByText("Metric definition")).not.toBeInTheDocument();
  });
});
