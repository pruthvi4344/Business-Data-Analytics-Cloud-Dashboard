import { apiRequest, apiUpload } from "@/api/client";
import type {
  AuditLogRecord,
  CurrentUser,
  CustomerRecord,
  CustomerSegment,
  ImportBatchRecord,
  KPISummary,
  KPITrends,
  OrderDetail,
  OrderListItem,
  OrderStatus,
  Page,
  ProductRecord,
  TokenResponse,
  UserRecord,
  UserRole,
  ValidationErrorRecord,
  ValidationRunRecord,
} from "@/types/api";

export const authApi = {
  login: (email: string, password: string) =>
    apiRequest<TokenResponse>("/auth/login", { method: "POST", json: { email, password }, skipAuthRetry: true }),
  me: () => apiRequest<CurrentUser>("/auth/me"),
  logout: () => apiRequest<void>("/auth/logout", { method: "POST" }),
};

export const usersApi = {
  list: (page: number, pageSize = 25) =>
    apiRequest<Page<UserRecord>>("/users", { query: { page, page_size: pageSize } }),
  create: (payload: { email: string; password: string; full_name: string; role: UserRole }) =>
    apiRequest<UserRecord>("/users", { method: "POST", json: payload }),
  update: (id: string, payload: { full_name?: string; role?: UserRole; is_active?: boolean }) =>
    apiRequest<UserRecord>(`/users/${id}`, { method: "PATCH", json: payload }),
};

export interface KpiFilters {
  region_id?: string;
  segment?: CustomerSegment;
  date_from?: string;
  date_to?: string;
  [key: string]: string | number | boolean | undefined | null;
}

export const kpiApi = {
  summary: (filters: KpiFilters) => apiRequest<KPISummary>("/kpis/summary", { query: filters }),
  trends: (filters: KpiFilters & { granularity?: string }) =>
    apiRequest<KPITrends>("/kpis/trends", { query: filters }),
};

export interface SalesFilters {
  region_id?: string;
  customer_id?: string;
  status?: OrderStatus;
  date_from?: string;
  date_to?: string;
  page?: number;
  page_size?: number;
  [key: string]: string | number | boolean | undefined | null;
}

export const salesApi = {
  list: (filters: SalesFilters) => apiRequest<Page<OrderListItem>>("/sales", { query: filters }),
  get: (id: string) => apiRequest<OrderDetail>(`/sales/${id}`),
};

export const customersApi = {
  list: (
    filters: { region_id?: string; segment?: CustomerSegment; search?: string; is_active?: boolean; page?: number } = {}
  ) => apiRequest<Page<CustomerRecord>>("/customers", { query: filters }),
};

export const productsApi = {
  list: (filters: { category?: string; search?: string; is_active?: boolean; page?: number } = {}) =>
    apiRequest<Page<ProductRecord>>("/products", { query: filters }),
};

export const importsApi = {
  upload: (file: File) => apiUpload<ImportBatchRecord>("/imports", file),
  get: (id: string) => apiRequest<ImportBatchRecord>(`/imports/${id}`),
};

export const validationApi = {
  listRuns: (page = 1, pageSize = 20) =>
    apiRequest<Page<ValidationRunRecord>>("/validation/runs", { query: { page, page_size: pageSize } }),
  getRun: (id: string) => apiRequest<ValidationRunRecord>(`/validation/runs/${id}`),
  listErrors: (runId: string, page = 1, pageSize = 50) =>
    apiRequest<Page<ValidationErrorRecord>>("/validation/errors", {
      query: { run_id: runId, page, page_size: pageSize },
    }),
};

export const auditApi = {
  list: (page = 1, pageSize = 25) =>
    apiRequest<Page<AuditLogRecord>>("/audit", { query: { page, page_size: pageSize } }),
};
