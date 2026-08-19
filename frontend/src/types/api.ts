export type UserRole = "ADMIN" | "ANALYST" | "MANAGER";
export type CustomerSegment = "SMB" | "MID_MARKET" | "ENTERPRISE";
export type OrderStatus = "PENDING" | "CONFIRMED" | "SHIPPED" | "DELIVERED" | "CANCELLED";
export type ImportStatus = "PENDING" | "PROCESSING" | "COMPLETED" | "FAILED";
export type ValidationRunStatus = "RUNNING" | "PASSED" | "PASSED_WITH_WARNINGS" | "FAILED";
export type ValidationSeverity = "CRITICAL" | "WARNING";

export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface CurrentUser {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface UserRecord {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
  last_login_at: string | null;
}

export interface KPIValue {
  metric: string;
  label: string;
  value: number | null;
  unit: "currency" | "count" | "percent";
  period_start: string | null;
  period_end: string | null;
  formula: string;
  definition: string;
  source_tables: string[];
  filters: string[];
  null_behavior: string;
  refresh_strategy: string;
  timezone: string;
  freshness: string | null;
}

export interface KPISummary {
  revenue: KPIValue;
  orders: KPIValue;
  aov: KPIValue;
  customers: KPIValue;
  target_attainment: KPIValue;
  revenue_growth: KPIValue;
  quality_rate: KPIValue;
}

export interface KPITrendPoint {
  period: string;
  revenue: number;
  orders: number;
}

export interface KPITrends {
  granularity: string;
  points: KPITrendPoint[];
}

export interface CustomerRecord {
  id: string;
  name: string;
  email: string | null;
  segment: CustomerSegment;
  region_id: string;
  region_name: string;
  is_active: boolean;
}

export interface ProductRecord {
  id: string;
  sku: string;
  name: string;
  category: string;
  unit_price: string;
  is_active: boolean;
}

export interface OrderListItem {
  id: string;
  order_number: string;
  customer_id: string;
  customer_name: string;
  region_id: string;
  region_name: string;
  order_date: string;
  status: OrderStatus;
  total_amount: string;
}

export interface OrderItemRecord {
  id: string;
  product_id: string;
  product_name: string;
  quantity: number;
  unit_price: string;
  line_total: string;
}

export interface OrderDetail extends OrderListItem {
  items: OrderItemRecord[];
}

export interface ImportBatchRecord {
  id: string;
  source_filename: string;
  format: "CSV" | "JSON";
  status: ImportStatus;
  row_count: number | null;
  validation_run_id: string | null;
  created_at: string;
}

export interface ValidationRunRecord {
  id: string;
  import_batch_id: string;
  status: ValidationRunStatus;
  total_records: number;
  accepted_records: number;
  rejected_records: number;
  warning_count: number;
  duplicate_count: number;
  missing_field_count: number;
  business_rule_failures: number;
  quality_rate: number | null;
  started_at: string | null;
  completed_at: string | null;
}

export interface ValidationErrorRecord {
  id: string;
  row_number: number;
  field: string | null;
  rule_code: string;
  severity: ValidationSeverity;
  message: string;
  raw_value: string | null;
  normalized_value: string | null;
}

export interface AuditLogRecord {
  id: string;
  actor_user_id: string | null;
  actor_email: string | null;
  action: string;
  target_type: string | null;
  target_id: string | null;
  context: Record<string, unknown> | null;
  created_at: string;
}

export interface ApiErrorBody {
  error: {
    code: string;
    message: string;
    details?: unknown;
    request_id: string;
  };
}
