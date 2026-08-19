import { describe, expect, it } from "vitest";

import { formatCurrency, formatDate, formatKpiValue, formatNumber, formatPercent } from "@/lib/format";

describe("formatCurrency", () => {
  it("formats a number as USD with no decimals", () => {
    expect(formatCurrency(1234.56)).toBe("$1,235");
  });

  it("accepts numeric strings", () => {
    expect(formatCurrency("500")).toBe("$500");
  });

  it("returns an em dash for null/undefined", () => {
    expect(formatCurrency(null)).toBe("—");
    expect(formatCurrency(undefined)).toBe("—");
  });
});

describe("formatNumber", () => {
  it("adds thousands separators", () => {
    expect(formatNumber(12000)).toBe("12,000");
  });

  it("returns an em dash for null", () => {
    expect(formatNumber(null)).toBe("—");
  });
});

describe("formatPercent", () => {
  it("converts a 0-100 value into a percentage string", () => {
    expect(formatPercent(50)).toBe("50%");
  });

  it("returns an em dash for null", () => {
    expect(formatPercent(null)).toBe("—");
  });
});

describe("formatKpiValue", () => {
  it("dispatches to currency formatting", () => {
    expect(formatKpiValue(1000, "currency")).toBe("$1,000");
  });

  it("dispatches to percent formatting", () => {
    expect(formatKpiValue(25, "percent")).toBe("25%");
  });

  it("dispatches to number formatting for count", () => {
    expect(formatKpiValue(42, "count")).toBe("42");
  });

  it("returns an em dash when value is null regardless of unit", () => {
    expect(formatKpiValue(null, "currency")).toBe("—");
  });
});

describe("formatDate", () => {
  it("formats an ISO date string", () => {
    expect(formatDate("2026-01-15")).toBe("Jan 15, 2026");
  });

  it("returns an em dash for missing values", () => {
    expect(formatDate(null)).toBe("—");
    expect(formatDate(undefined)).toBe("—");
  });
});
