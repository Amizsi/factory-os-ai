import axios, { AxiosError } from "axios";

const api = axios.create({
  baseURL: "/api",
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("access_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  async (error: AxiosError) => {
    const originalRequest = error.config as any;
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      const refresh = localStorage.getItem("refresh_token");
      if (refresh) {
        try {
          const { data } = await axios.post("/api/auth/refresh/", { refresh_token: refresh });
          localStorage.setItem("access_token", data.access_token);
          originalRequest.headers.Authorization = `Bearer ${data.access_token}`;
          return api(originalRequest);
        } catch {
          localStorage.removeItem("access_token");
          localStorage.removeItem("refresh_token");
          window.location.href = "/login";
        }
      }
    }
    return Promise.reject(error);
  }
);

export default api;

// API helpers
export const authAPI = {
  login: (data: { email: string; password: string; device_name?: string }) =>
    api.post("/auth/login/", data),
  verifyMFA: (data: { code: string; session_id: string; method: string }) =>
    api.post("/auth/verify_mfa/", data),
  logout: (refresh_token: string) => api.post("/auth/logout/", { refresh_token }),
  me: () => api.get("/auth/me/"),
  setupMFA: (method: string) => api.post("/auth/setup_mfa/", { method }),
  verifyMFASetup: (code: string) => api.post("/auth/verify_mfa_setup/", { code }),
  disableMFA: () => api.post("/auth/disable_mfa/"),
  changePassword: (data: { current_password: string; new_password: string; confirm_password: string }) =>
    api.post("/auth/change_password/", data),
  updateProfile: (data: any) => api.patch("/auth/update_profile/", data),
};

export const tenantsAPI = {
  list: (params?: any) => api.get("/tenants/", { params }),
  detail: (id: string) => api.get(`/tenants/${id}/`),
  create: (data: any) => api.post("/tenants/", data),
  update: (id: string, data: any) => api.patch(`/tenants/${id}/`, data),
  delete: (id: string) => api.delete(`/tenants/${id}/`),
  suspend: (id: string) => api.post(`/tenants/${id}/suspend/`),
  activate: (id: string) => api.post(`/tenants/${id}/activate/`),
  settings: (id: string) => api.get(`/tenants/${id}/settings/`),
  updateSettings: (id: string, data: any) => api.patch(`/tenants/${id}/settings/`, data),
  stats: (id: string) => api.get(`/tenants/${id}/stats/`),
};

export const usersAPI = {
  list: (params?: any) => api.get("/users/", { params }),
  detail: (id: string) => api.get(`/users/${id}/`),
  create: (data: any) => api.post("/users/", data),
  update: (id: string, data: any) => api.patch(`/users/${id}/`, data),
  delete: (id: string) => api.delete(`/users/${id}/`),
  lock: (id: string) => api.post(`/users/${id}/lock/`),
  unlock: (id: string) => api.post(`/users/${id}/unlock/`),
  resetPassword: (id: string) => api.post(`/users/${id}/reset_password/`),
  sessions: (id: string) => api.get(`/users/${id}/sessions/`),
  loginHistory: (id: string) => api.get(`/users/${id}/login_history/`),
};

export const rolesAPI = {
  list: (params?: any) => api.get("/roles/", { params }),
  detail: (id: string) => api.get(`/roles/${id}/`),
  create: (data: any) => api.post("/roles/", data),
  update: (id: string, data: any) => api.patch(`/roles/${id}/`, data),
  delete: (id: string) => api.delete(`/roles/${id}/`),
  permissions: (id: string) => api.get(`/roles/${id}/permissions/`),
  updatePermissions: (id: string, data: any) => api.post(`/roles/${id}/update_permissions/`, data),
};

export const permissionsAPI = {
  list: (params?: any) => api.get("/permissions/", { params }),
  groups: () => api.get("/permissions/groups/"),
};

export const dashboardAPI = {
  superAdmin: () => api.get("/dashboard/super-admin/"),
  factory: () => api.get("/dashboard/factory/"),
};

export const licensesAPI = {
  list: (params?: any) => api.get("/licenses/", { params }),
  detail: (id: string) => api.get(`/licenses/${id}/`),
  validate: (id: string) => api.post(`/licenses/${id}/validate/`),
  renew: (id: string, days?: number) => api.post(`/licenses/${id}/renew/`, { days }),
  upgrade: (id: string, plan_id: string) => api.post(`/licenses/${id}/upgrade/`, { plan_id }),
};

export const plansAPI = {
  list: () => api.get("/plans/"),
};

export const featuresAPI = {
  list: () => api.get("/features/"),
  check: (id: string) => api.get(`/features/${id}/check/`),
};

export const auditAPI = {
  logs: (params?: any) => api.get("/audit-logs/", { params }),
  activity: (params?: any) => api.get("/activity-logs/", { params }),
  security: (params?: any) => api.get("/security-logs/", { params }),
};

export const errorsAPI = {
  list: (params?: any) => api.get("/errors/", { params }),
  detail: (id: string) => api.get(`/errors/${id}/`),
  resolve: (id: string) => api.post(`/errors/${id}/resolve/`),
  assign: (id: string, user_id: string) => api.post(`/errors/${id}/assign/`, { user_id }),
  addComment: (id: string, text: string) => api.post(`/errors/${id}/add_comment/`, { text }),
};

export const organizationAPI = {
  list: () => api.get("/organization/"),
  tree: () => api.get("/organization/tree/"),
  create: (data: any) => api.post("/organization/", data),
  update: (id: string, data: any) => api.patch(`/organization/${id}/`, data),
  delete: (id: string) => api.delete(`/organization/${id}/`),
  move: (id: string, parent_id: string) => api.post(`/organization/${id}/move/`, { parent_id }),
};

export const securityAPI = {
  policy: () => api.get("/security-policy/"),
  updatePolicy: (data: any) => api.patch("/security-policy/1/", data),
  whitelist: () => api.get("/ip-whitelist/"),
  blacklist: () => api.get("/ip-blacklist/"),
};

export const notificationsAPI = {
  list: () => api.get("/notifications/"),
  markRead: (id: string) => api.post(`/notifications/${id}/mark_read/`),
  markAllRead: () => api.post("/notifications/mark_all_read/"),
};

export const apiKeysAPI = {
  list: () => api.get("/api-keys/"),
  create: (data: any) => api.post("/api-keys/", data),
  revoke: (id: string) => api.post(`/api-keys/${id}/revoke/`),
};

export const supportAPI = {
  tickets: (params?: any) => api.get("/tickets/", { params }),
  createTicket: (data: any) => api.post("/tickets/", data),
  articles: () => api.get("/articles/"),
  announcements: () => api.get("/announcements/"),
};

export const backupAPI = {
  jobs: () => api.get("/backup-jobs/"),
  create: (data: any) => api.post("/backup-jobs/", data),
  restore: (id: string) => api.post(`/backup-jobs/${id}/restore/`),
};

export const schedulerAPI = {
  tasks: () => api.get("/scheduled-tasks/"),
  create: (data: any) => api.post("/scheduled-tasks/", data),
  pause: (id: string) => api.post(`/scheduled-tasks/${id}/pause/`),
  resume: (id: string) => api.post(`/scheduled-tasks/${id}/resume/`),
};

export const monitoringAPI = {
  health: () => api.get("/health/all/"),
  live: () => api.get("/health/live/"),
};
﻿
// Phase 2 API methods
export const plcsAPI = {
  list: (p?: any) => api.get("/plcs/", { params: p }),
  detail: (id: string) => api.get(`/plcs/${id}/`),
  create: (d: any) => api.post("/plcs/", d),
  update: (id: string, d: any) => api.patch(`/plcs/${id}/`, d),
  delete: (id: string) => api.delete(`/plcs/${id}/`),
  test: (id: string) => api.post(`/plcs/${id}/test/`),
  discover: (id: string) => api.post(`/plcs/${id}/discover/`),
  scan: (id: string) => api.post(`/plcs/${id}/scan/`),
  status: (id: string) => api.get(`/plcs/${id}/status/`),
  tags: (id: string, p?: any) => api.get(`/plcs/${id}/tags/`, { params: p }),
  createTag: (id: string, d: any) => api.post(`/plcs/${id}/tags/`, d),
  bulkTags: (id: string, d: any) => api.post(`/plcs/${id}/tags/bulk/`, d),
};
export const tagsAPI = {
  list: (p?: any) => api.get("/tags/", { params: p }),
  detail: (id: string) => api.get(`/tags/${id}/`),
  update: (id: string, d: any) => api.patch(`/tags/${id}/`, d),
  delete: (id: string) => api.delete(`/tags/${id}/`),
  history: (id: string, p?: any) => api.get(`/tags/${id}/history/`, { params: p }),
  write: (id: string, v: any) => api.post(`/tags/${id}/write/`, { value: v }),
  statistics: (id: string) => api.get(`/tags/${id}/statistics/`),
  alarms: (id: string) => api.get(`/tags/${id}/alarms/`),
  bulkRead: (d: any) => api.post("/tags/bulk-read/", d),
};
export const tagGroupsAPI = {
  list: (p?: any) => api.get("/tag-groups/", { params: p }),
  create: (d: any) => api.post("/tag-groups/", d),
  update: (id: string, d: any) => api.patch(`/tag-groups/${id}/`, d),
  delete: (id: string) => api.delete(`/tag-groups/${id}/`),
};
export const alarmsAPI = {
  list: (p?: any) => api.get("/alarms/", { params: p }),
  update: (id: string, d: any) => api.patch(`/alarms/${id}/`, d),
  acknowledge: (id: string) => api.post(`/alarms/${id}/acknowledge/`),
  resolve: (id: string) => api.post(`/alarms/${id}/resolve/`),
};
export const formsAPI = {
  list: (p?: any) => api.get("/forms/", { params: p }),
  detail: (id: string) => api.get(`/forms/${id}/`),
  create: (d: any) => api.post("/forms/", d),
  update: (id: string, d: any) => api.patch(`/forms/${id}/`, d),
  delete: (id: string) => api.delete(`/forms/${id}/`),
  publish: (id: string) => api.post(`/forms/${id}/publish/`),
  submit: (id: string, d: any) => api.post(`/forms/${id}/submit/`, d),
  submissions: (id: string, p?: any) => api.get(`/forms/${id}/submissions/`, { params: p }),
  submissionDetail: (fid: string, sid: string) => api.get(`/forms/${fid}/submissions/${sid}/`),
};
export const datasetsAPI = {
  list: (p?: any) => api.get("/datasets/", { params: p }),
  detail: (id: string) => api.get(`/datasets/${id}/`),
  create: (d: any) => api.post("/datasets/", d),
  update: (id: string, d: any) => api.patch(`/datasets/${id}/`, d),
  delete: (id: string) => api.delete(`/datasets/${id}/`),
  refresh: (id: string) => api.post(`/datasets/${id}/refresh/`),
  query: (id: string, d: any) => api.post(`/datasets/${id}/query/`, d),
  schema: (id: string) => api.get(`/datasets/${id}/schema/`),
  exportDs: (id: string, fmt: string) => api.post(`/datasets/${id}/export/`, { format: fmt }),
};
export const dataSourcesAPI = {
  list: (p?: any) => api.get("/data-sources/", { params: p }),
  create: (d: any) => api.post("/data-sources/", d),
  update: (id: string, d: any) => api.patch(`/data-sources/${id}/`, d),
  delete: (id: string) => api.delete(`/data-sources/${id}/`),
};
export const analysisAPI = {
  query: (d: any) => api.post("/analyze/query/", d),
  pivot: (d: any) => api.post("/analyze/pivot/", d),
  aggregate: (d: any) => api.post("/analyze/aggregate/", d),
  timeseries: (d: any) => api.post("/analyze/timeseries/", d),
  list: (p?: any) => api.get("/analyses/", { params: p }),
  detail: (id: string) => api.get(`/analyses/${id}/`),
  create: (d: any) => api.post("/analyses/", d),
  update: (id: string, d: any) => api.patch(`/analyses/${id}/`, d),
  delete: (id: string) => api.delete(`/analyses/${id}/`),
};
export const chartsAPI = {
  render: (d: any) => api.post("/charts/render/", d),
  types: () => api.get("/charts/types/"),
};
export const formulasAPI = {
  list: (p?: any) => api.get("/formulas/", { params: p }),
  detail: (id: string) => api.get(`/formulas/${id}/`),
  create: (d: any) => api.post("/formulas/", d),
  update: (id: string, d: any) => api.patch(`/formulas/${id}/`, d),
  delete: (id: string) => api.delete(`/formulas/${id}/`),
  validate: (d: any) => api.post("/formulas/validate/", d),
  evaluate: (d: any) => api.post("/formulas/evaluate/", d),
  functions: () => api.get("/formulas/functions/"),
};
export const dashboardsAPI = {
  list: (p?: any) => api.get("/dashboards/", { params: p }),
  detail: (id: string) => api.get(`/dashboards/${id}/`),
  create: (d: any) => api.post("/dashboards/", d),
  update: (id: string, d: any) => api.patch(`/dashboards/${id}/`, d),
  delete: (id: string) => api.delete(`/dashboards/${id}/`),
  duplicate: (id: string) => api.post(`/dashboards/${id}/duplicate/`),
  templates: () => api.get("/dashboard-templates/"),
};
export const widgetsAPI = {
  list: (p?: any) => api.get("/widgets/", { params: p }),
  create: (d: any) => api.post("/widgets/", d),
  update: (id: string, d: any) => api.patch(`/widgets/${id}/`, d),
  delete: (id: string) => api.delete(`/widgets/${id}/`),
};
export const monitoringAPI2 = {
  live: () => api.get("/monitoring/live/"),
  health: () => api.get("/monitoring/health/"),
  performance: () => api.get("/monitoring/performance/"),
  heartbeat: () => api.get("/monitoring/heartbeat/"),
  latency: () => api.get("/monitoring/latency/"),
};
export const reportsAPI = {
  list: (p?: any) => api.get("/reports/", { params: p }),
  detail: (id: string) => api.get(`/reports/${id}/`),
  create: (d: any) => api.post("/reports/", d),
  update: (id: string, d: any) => api.patch(`/reports/${id}/`, d),
  delete: (id: string) => api.delete(`/reports/${id}/`),
  generate: (id: string) => api.post(`/reports/${id}/generate/`),
  schedule: (id: string, d: any) => api.post(`/reports/${id}/schedule/`, d),
  deleteSchedule: (id: string) => api.delete(`/reports/${id}/schedule/`),
};

// ─── Phase 3: Alarm Engine ───────────────────────────────
export const alarmRulesAPI = {
  list: (p?: any) => api.get("/alarm-rules/", { params: p }),
  detail: (id: string) => api.get(`/alarm-rules/${id}/`),
  create: (d: any) => api.post("/alarm-rules/", d),
  update: (id: string, d: any) => api.patch(`/alarm-rules/${id}/`, d),
  delete: (id: string) => api.delete(`/alarm-rules/${id}/`),
  toggle: (id: string) => api.post(`/alarm-rules/${id}/toggle/`),
  dashboard: () => api.get("/alarm-rules/dashboard/"),
};

export const alarmEventsAPI = {
  list: (p?: any) => api.get("/alarm-events/", { params: p }),
  detail: (id: string) => api.get(`/alarm-events/${id}/`),
  acknowledge: (id: string, d?: any) => api.post(`/alarm-events/${id}/acknowledge/`, d),
  resolve: (id: string, d?: any) => api.post(`/alarm-events/${id}/resolve/`, d),
  shelve: (id: string, d?: any) => api.post(`/alarm-events/${id}/shelve/`, d),
  timeline: (p?: any) => api.get("/alarm-events/timeline/", { params: p }),
  stats: () => api.get("/alarm-events/stats/"),
};

export const alarmEscalationsAPI = {
  list: (p?: any) => api.get("/alarm-escalations/", { params: p }),
  create: (d: any) => api.post("/alarm-escalations/", d),
  update: (id: string, d: any) => api.patch(`/alarm-escalations/${id}/`, d),
  delete: (id: string) => api.delete(`/alarm-escalations/${id}/`),
};

export const lockScreensAPI = {
  list: (p?: any) => api.get("/lock-screens/", { params: p }),
  detail: (id: string) => api.get(`/lock-screens/${id}/`),
  resolveLock: (id: string, d: any) => api.post(`/lock-screens/${id}/resolve_lock/`, d),
};

// ─── Phase 3: Incident Management ──────────────────────
export const incidentsAPI = {
  list: (p?: any) => api.get("/incidents/", { params: p }),
  detail: (id: string) => api.get(`/incidents/${id}/`),
  create: (d: any) => api.post("/incidents/", d),
  update: (id: string, d: any) => api.patch(`/incidents/${id}/`, d),
  delete: (id: string) => api.delete(`/incidents/${id}/`),
  assign: (id: string, d: any) => api.post(`/incidents/${id}/assign/`, d),
  start: (id: string) => api.post(`/incidents/${id}/start/`),
  resolve: (id: string, d: any) => api.post(`/incidents/${id}/resolve/`, d),
  close: (id: string, d?: any) => api.post(`/incidents/${id}/close/`, d),
  dashboard: () => api.get("/incidents/dashboard/"),
  timeline: (id: string) => api.get(`/incidents/${id}/timeline/`),
  addTimeline: (id: string, d: any) => api.post(`/incidents/${id}/add_timeline/`, d),
};

export const incidentTimelineAPI = {
  list: (p?: any) => api.get("/incident-timeline/", { params: p }),
};

export const incidentAttachmentsAPI = {
  list: (p?: any) => api.get("/incident-attachments/", { params: p }),
  create: (d: any) => api.post("/incident-attachments/", d),
  delete: (id: string) => api.delete(`/incident-attachments/${id}/`),
};

export const slasAPI = {
  list: (p?: any) => api.get("/slas/", { params: p }),
  detail: (id: string) => api.get(`/slas/${id}/`),
  create: (d: any) => api.post("/slas/", d),
  update: (id: string, d: any) => api.patch(`/slas/${id}/`, d),
  delete: (id: string) => api.delete(`/slas/${id}/`),
};

// ─── Phase 3: Workflow Engine ─────────────────────────
export const workflowsAPI = {
  list: (p?: any) => api.get("/workflows/", { params: p }),
  detail: (id: string) => api.get(`/workflows/${id}/`),
  create: (d: any) => api.post("/workflows/", d),
  update: (id: string, d: any) => api.patch(`/workflows/${id}/`, d),
  delete: (id: string) => api.delete(`/workflows/${id}/`),
  activate: (id: string) => api.post(`/workflows/${id}/activate/`),
  deactivate: (id: string) => api.post(`/workflows/${id}/deactivate/`),
};

export const workflowStepsAPI = {
  list: (p?: any) => api.get("/workflow-steps/", { params: p }),
  create: (d: any) => api.post("/workflow-steps/", d),
  update: (id: string, d: any) => api.patch(`/workflow-steps/${id}/`, d),
  delete: (id: string) => api.delete(`/workflow-steps/${id}/`),
};

export const workflowInstancesAPI = {
  list: (p?: any) => api.get("/workflow-instances/", { params: p }),
  detail: (id: string) => api.get(`/workflow-instances/${id}/`),
  create: (d: any) => api.post("/workflow-instances/", d),
  approve: (id: string, d?: any) => api.post(`/workflow-instances/${id}/approve/`, d),
  reject: (id: string, d?: any) => api.post(`/workflow-instances/${id}/reject/`, d),
  delegate: (id: string, d: any) => api.post(`/workflow-instances/${id}/delegate/`, d),
  cancel: (id: string) => api.post(`/workflow-instances/${id}/cancel/`),
  myTasks: () => api.get("/workflow-instances/my_tasks/"),
  dashboard: () => api.get("/workflow-instances/dashboard/"),
};

export const workflowApprovalsAPI = {
  list: (p?: any) => api.get("/workflow-approvals/", { params: p }),
};

export const workflowAssignmentsAPI = {
  list: (p?: any) => api.get("/workflow-assignments/", { params: p }),
};

// ─── Phase 3: Notification Engine ─────────────────────
export const notificationTemplatesAPI = {
  list: (p?: any) => api.get("/notification-templates/", { params: p }),
  detail: (id: string) => api.get(`/notification-templates/${id}/`),
  create: (d: any) => api.post("/notification-templates/", d),
  update: (id: string, d: any) => api.patch(`/notification-templates/${id}/`, d),
  delete: (id: string) => api.delete(`/notification-templates/${id}/`),
};

export const notificationChannelsAPI = {
  list: (p?: any) => api.get("/notification-channels/", { params: p }),
  detail: (id: string) => api.get(`/notification-channels/${id}/`),
  create: (d: any) => api.post("/notification-channels/", d),
  update: (id: string, d: any) => api.patch(`/notification-channels/${id}/`, d),
  delete: (id: string) => api.delete(`/notification-channels/${id}/`),
};

export const notificationDispatchesAPI = {
  list: (p?: any) => api.get("/notification-dispatches/", { params: p }),
  detail: (id: string) => api.get(`/notification-dispatches/${id}/`),
  create: (d: any) => api.post("/notification-dispatches/", d),
  markSent: (id: string) => api.post(`/notification-dispatches/${id}/mark_sent/`),
  markDelivered: (id: string) => api.post(`/notification-dispatches/${id}/mark_delivered/`),
  markRead: (id: string) => api.post(`/notification-dispatches/${id}/mark_read/`),
  retry: (id: string) => api.post(`/notification-dispatches/${id}/retry/`),
  stats: () => api.get("/notification-dispatches/stats/"),
};

export const notificationRulesAPI = {
  list: (p?: any) => api.get("/notification-rules/", { params: p }),
  detail: (id: string) => api.get(`/notification-rules/${id}/`),
  create: (d: any) => api.post("/notification-rules/", d),
  update: (id: string, d: any) => api.patch(`/notification-rules/${id}/`, d),
  delete: (id: string) => api.delete(`/notification-rules/${id}/`),
};

export const subscribersAPI = {
  list: (p?: any) => api.get("/subscribers/", { params: p }),
  myPrefs: () => api.get("/subscribers/my_prefs/"),
  updateMyPrefs: (d: any) => api.post("/subscribers/update_my_prefs/", d),
};

// ─── Phase 3: CAPA ────────────────────────────────────
export const capaRequestsAPI = {
  list: (p?: any) => api.get("/capa-requests/", { params: p }),
  detail: (id: string) => api.get(`/capa-requests/${id}/`),
  create: (d: any) => api.post("/capa-requests/", d),
  update: (id: string, d: any) => api.patch(`/capa-requests/${id}/`, d),
  delete: (id: string) => api.delete(`/capa-requests/${id}/`),
  submit: (id: string) => api.post(`/capa-requests/${id}/submit/`),
  start: (id: string) => api.post(`/capa-requests/${id}/start/`),
  submitForReview: (id: string) => api.post(`/capa-requests/${id}/submit_for_review/`),
  approve: (id: string, d?: any) => api.post(`/capa-requests/${id}/approve/`, d),
  implement: (id: string) => api.post(`/capa-requests/${id}/implement/`),
  verify: (id: string, d: any) => api.post(`/capa-requests/${id}/verify/`, d),
  close: (id: string) => api.post(`/capa-requests/${id}/close/`),
  dashboard: () => api.get("/capa-requests/dashboard/"),
};

export const capaActionsAPI = {
  list: (p?: any) => api.get("/capa-actions/", { params: p }),
  create: (d: any) => api.post("/capa-actions/", d),
  update: (id: string, d: any) => api.patch(`/capa-actions/${id}/`, d),
  complete: (id: string, d?: any) => api.post(`/capa-actions/${id}/complete/`, d),
};

export const capaAttachmentsAPI = {
  list: (p?: any) => api.get("/capa-attachments/", { params: p }),
  create: (d: any) => api.post("/capa-attachments/", d),
  delete: (id: string) => api.delete(`/capa-attachments/${id}/`),
};

export const capaTimelineAPI = {
  list: (p?: any) => api.get("/capa-timeline/", { params: p }),
};
// ═══════════════════════════════════════════════════════════════════════
// Phase 4 — Manufacturing Execution Core (MES)
// ═══════════════════════════════════════════════════════════════════════

// ─── Organization (Factory) ───────────────────────────────────────────
export const companyAPI = {
  list: (p?: any) => api.get("/companies/", { params: p }),
  create: (d: any) => api.post("/companies/", d),
  get: (id: string) => api.get(`/companies/${id}/`),
  update: (id: string, d: any) => api.patch(`/companies/${id}/`, d),
  delete: (id: string) => api.delete(`/companies/${id}/`),
};
export const factorySiteAPI = {
  list: (p?: any) => api.get("/factory-sites/", { params: p }),
  create: (d: any) => api.post("/factory-sites/", d),
  get: (id: string) => api.get(`/factory-sites/${id}/`),
  update: (id: string, d: any) => api.patch(`/factory-sites/${id}/`, d),
  delete: (id: string) => api.delete(`/factory-sites/${id}/`),
};
export const buildingAPI = {
  list: (p?: any) => api.get("/buildings/", { params: p }),
  create: (d: any) => api.post("/buildings/", d),
  get: (id: string) => api.get(`/buildings/${id}/`),
  update: (id: string, d: any) => api.patch(`/buildings/${id}/`, d),
  delete: (id: string) => api.delete(`/buildings/${id}/`),
};
export const floorAPI = {
  list: (p?: any) => api.get("/floors/", { params: p }),
  create: (d: any) => api.post("/floors/", d),
  get: (id: string) => api.get(`/floors/${id}/`),
  update: (id: string, d: any) => api.patch(`/floors/${id}/`, d),
  delete: (id: string) => api.delete(`/floors/${id}/`),
};
export const departmentAPI = {
  list: (p?: any) => api.get("/departments/", { params: p }),
  create: (d: any) => api.post("/departments/", d),
  get: (id: string) => api.get(`/departments/${id}/`),
  update: (id: string, d: any) => api.patch(`/departments/${id}/`, d),
  delete: (id: string) => api.delete(`/departments/${id}/`),
};
export const sectionAPI = {
  list: (p?: any) => api.get("/sections/", { params: p }),
  create: (d: any) => api.post("/sections/", d),
  get: (id: string) => api.get(`/sections/${id}/`),
  update: (id: string, d: any) => api.patch(`/sections/${id}/`, d),
  delete: (id: string) => api.delete(`/sections/${id}/`),
};
export const productionHallAPI = {
  list: (p?: any) => api.get("/production-halls/", { params: p }),
  create: (d: any) => api.post("/production-halls/", d),
  get: (id: string) => api.get(`/production-halls/${id}/`),
  update: (id: string, d: any) => api.patch(`/production-halls/${id}/`, d),
  delete: (id: string) => api.delete(`/production-halls/${id}/`),
};
export const orgTreeAPI = {
  get: (p?: any) => api.get("/org-tree/", { params: p }),
};

// ─── Personnel ────────────────────────────────────────────────────────
export const employeeAPI = {
  list: (p?: any) => api.get("/employees/", { params: p }),
  create: (d: any) => api.post("/employees/", d),
  get: (id: string) => api.get(`/employees/${id}/`),
  update: (id: string, d: any) => api.patch(`/employees/${id}/`, d),
  delete: (id: string) => api.delete(`/employees/${id}/`),
};
export const employeeSkillAPI = {
  list: (p?: any) => api.get("/employee-skills/", { params: p }),
  create: (d: any) => api.post("/employee-skills/", d),
  get: (id: string) => api.get(`/employee-skills/${id}/`),
  update: (id: string, d: any) => api.patch(`/employee-skills/${id}/`, d),
  delete: (id: string) => api.delete(`/employee-skills/${id}/`),
};
export const employeeEducationAPI = {
  list: (p?: any) => api.get("/employee-education/", { params: p }),
  create: (d: any) => api.post("/employee-education/", d),
  get: (id: string) => api.get(`/employee-education/${id}/`),
  update: (id: string, d: any) => api.patch(`/employee-education/${id}/`, d),
  delete: (id: string) => api.delete(`/employee-education/${id}/`),
};

// ─── Shift ────────────────────────────────────────────────────────────
export const shiftTypeAPI = {
  list: (p?: any) => api.get("/shift-types/", { params: p }),
  create: (d: any) => api.post("/shift-types/", d),
  get: (id: string) => api.get(`/shift-types/${id}/`),
  update: (id: string, d: any) => api.patch(`/shift-types/${id}/`, d),
  delete: (id: string) => api.delete(`/shift-types/${id}/`),
};
export const shiftAssignmentAPI = {
  list: (p?: any) => api.get("/shift-assignments/", { params: p }),
  bulkCreate: (d: any) => api.post("/shift-assignments/bulk-create/", d),
  get: (id: string) => api.get(`/shift-assignments/${id}/`),
  update: (id: string, d: any) => api.patch(`/shift-assignments/${id}/`, d),
  delete: (id: string) => api.delete(`/shift-assignments/${id}/`),
};
export const shiftSwapAPI = {
  list: (p?: any) => api.get("/shift-swaps/", { params: p }),
  request: (d: any) => api.post("/shift-swaps/", d),
  approve: (id: string) => api.post(`/shift-swaps/${id}/approve/`),
  reject: (id: string) => api.post(`/shift-swaps/${id}/reject/`),
};
export const shiftExceptionAPI = {
  list: (p?: any) => api.get("/shift-exceptions/", { params: p }),
  create: (d: any) => api.post("/shift-exceptions/", d),
  get: (id: string) => api.get(`/shift-exceptions/${id}/`),
  update: (id: string, d: any) => api.patch(`/shift-exceptions/${id}/`, d),
  delete: (id: string) => api.delete(`/shift-exceptions/${id}/`),
};

// ─── Production ───────────────────────────────────────────────────────
export const productionLineAPI = {
  list: (p?: any) => api.get("/production-lines/", { params: p }),
  create: (d: any) => api.post("/production-lines/", d),
  get: (id: string) => api.get(`/production-lines/${id}/`),
  update: (id: string, d: any) => api.patch(`/production-lines/${id}/`, d),
  delete: (id: string) => api.delete(`/production-lines/${id}/`),
};
export const machineGroupAPI = {
  list: (p?: any) => api.get("/machine-groups/", { params: p }),
  create: (d: any) => api.post("/machine-groups/", d),
  get: (id: string) => api.get(`/machine-groups/${id}/`),
  update: (id: string, d: any) => api.patch(`/machine-groups/${id}/`, d),
  delete: (id: string) => api.delete(`/machine-groups/${id}/`),
};
export const machineAPI = {
  list: (p?: any) => api.get("/machines/", { params: p }),
  create: (d: any) => api.post("/machines/", d),
  get: (id: string) => api.get(`/machines/${id}/`),
  update: (id: string, d: any) => api.patch(`/machines/${id}/`, d),
  delete: (id: string) => api.delete(`/machines/${id}/`),
  telemetry: (id: string, p?: any) => api.get(`/machines/${id}/telemetry/`, { params: p }),
  status: (id: string, d: any) => api.post(`/machines/${id}/status/`, d),
};

// ─── Work Orders ──────────────────────────────────────────────────────
export const workOrderAPI = {
  list: (p?: any) => api.get("/work-orders/", { params: p }),
  create: (d: any) => api.post("/work-orders/", d),
  get: (id: string) => api.get(`/work-orders/${id}/`),
  update: (id: string, d: any) => api.patch(`/work-orders/${id}/`, d),
  delete: (id: string) => api.delete(`/work-orders/${id}/`),
  start: (id: string, d?: any) => api.post(`/work-orders/${id}/start/`, d),
  complete: (id: string, d?: any) => api.post(`/work-orders/${id}/complete/`, d),
  pause: (id: string) => api.post(`/work-orders/${id}/pause/`),
  resume: (id: string) => api.post(`/work-orders/${id}/resume/`),
  timeline: (id: string, p?: any) => api.get(`/work-orders/${id}/timeline/`, { params: p }),
};

// ─── Manufacturing ────────────────────────────────────────────────────
export const bomAPI = {
  list: (p?: any) => api.get("/boms/", { params: p }),
  create: (d: any) => api.post("/boms/", d),
  get: (id: string) => api.get(`/boms/${id}/`),
  update: (id: string, d: any) => api.patch(`/boms/${id}/`, d),
  delete: (id: string) => api.delete(`/boms/${id}/`),
};
export const bomItemAPI = {
  list: (p?: any) => api.get("/bom-items/", { params: p }),
  create: (d: any) => api.post("/bom-items/", d),
  get: (id: string) => api.get(`/bom-items/${id}/`),
  update: (id: string, d: any) => api.patch(`/bom-items/${id}/`, d),
  delete: (id: string) => api.delete(`/bom-items/${id}/`),
};
export const routingAPI = {
  list: (p?: any) => api.get("/routings/", { params: p }),
  create: (d: any) => api.post("/routings/", d),
  get: (id: string) => api.get(`/routings/${id}/`),
  update: (id: string, d: any) => api.patch(`/routings/${id}/`, d),
  delete: (id: string) => api.delete(`/routings/${id}/`),
};
export const routingStepAPI = {
  list: (p?: any) => api.get("/routing-steps/", { params: p }),
  create: (d: any) => api.post("/routing-steps/", d),
  get: (id: string) => api.get(`/routing-steps/${id}/`),
  update: (id: string, d: any) => api.patch(`/routing-steps/${id}/`, d),
  delete: (id: string) => api.delete(`/routing-steps/${id}/`),
};
export const shiftReportAPI = {
  list: (p?: any) => api.get("/shift-reports/", { params: p }),
  create: (d: any) => api.post("/shift-reports/", d),
  get: (id: string) => api.get(`/shift-reports/${id}/`),
  update: (id: string, d: any) => api.patch(`/shift-reports/${id}/`, d),
  submit: (id: string, d?: any) => api.post(`/shift-reports/${id}/submit/`, d),
};
export const downtimeEventAPI = {
  list: (p?: any) => api.get("/downtime-events/", { params: p }),
  create: (d: any) => api.post("/downtime-events/", d),
  get: (id: string) => api.get(`/downtime-events/${id}/`),
  update: (id: string, d: any) => api.patch(`/downtime-events/${id}/`, d),
};
export const qualityCheckAPI = {
  list: (p?: any) => api.get("/quality-checks/", { params: p }),
  create: (d: any) => api.post("/quality-checks/", d),
  get: (id: string) => api.get(`/quality-checks/${id}/`),
  update: (id: string, d: any) => api.patch(`/quality-checks/${id}/`, d),
};

// ─── KPI Engine ───────────────────────────────────────────────────────
export const kpiDefinitionAPI = {
  list: (p?: any) => api.get("/kpi-definitions/", { params: p }),
  create: (d: any) => api.post("/kpi-definitions/", d),
  get: (id: string) => api.get(`/kpi-definitions/${id}/`),
  update: (id: string, d: any) => api.patch(`/kpi-definitions/${id}/`, d),
  delete: (id: string) => api.delete(`/kpi-definitions/${id}/`),
  calculate: (id: string, d?: any) => api.post(`/kpi-definitions/${id}/calculate/`, d),
};
export const kpiRecordAPI = {
  list: (p?: any) => api.get("/kpi-records/", { params: p }),
  create: (d: any) => api.post("/kpi-records/", d),
};
export const scoreDefinitionAPI = {
  list: (p?: any) => api.get("/score-definitions/", { params: p }),
  create: (d: any) => api.post("/score-definitions/", d),
  get: (id: string) => api.get(`/score-definitions/${id}/`),
  update: (id: string, d: any) => api.patch(`/score-definitions/${id}/`, d),
  delete: (id: string) => api.delete(`/score-definitions/${id}/`),
  evaluate: (id: string, d?: any) => api.post(`/score-definitions/${id}/evaluate/`, d),
};
export const scoreRecordAPI = {
  list: (p?: any) => api.get("/score-records/", { params: p }),
  create: (d: any) => api.post("/score-records/", d),
  leaderboard: (p?: any) => api.get("/score-records/leaderboard/", { params: p }),
};
export const evaluationCycleAPI = {
  list: (p?: any) => api.get("/evaluation-cycles/", { params: p }),
  create: (d: any) => api.post("/evaluation-cycles/", d),
  get: (id: string) => api.get(`/evaluation-cycles/${id}/`),
  update: (id: string, d: any) => api.patch(`/evaluation-cycles/${id}/`, d),
  close: (id: string) => api.post(`/evaluation-cycles/${id}/close/`),
};

// ─── Attendance ───────────────────────────────────────────────────────
export const attendanceLogAPI = {
  list: (p?: any) => api.get("/attendance-logs/", { params: p }),
  create: (d: any) => api.post("/attendance-logs/", d),
  clockIn: (d: any) => api.post("/attendance-logs/clock-in/", d),
  clockOut: (d: any) => api.post("/attendance-logs/clock-out/", d),
  stats: (p?: any) => api.get("/attendance-logs/stats/", { params: p }),
};
export const attendanceSummaryAPI = {
  list: (p?: any) => api.get("/attendance-summaries/", { params: p }),
  get: (id: string) => api.get(`/attendance-summaries/${id}/`),
};

// ─── Tasks ────────────────────────────────────────────────────────────
export const taskAPI = {
  list: (p?: any) => api.get("/tasks/", { params: p }),
  create: (d: any) => api.post("/tasks/", d),
  get: (id: string) => api.get(`/tasks/${id}/`),
  update: (id: string, d: any) => api.patch(`/tasks/${id}/`, d),
  delete: (id: string) => api.delete(`/tasks/${id}/`),
  assign: (id: string, d: any) => api.post(`/tasks/${id}/assign/`, d),
  start: (id: string) => api.post(`/tasks/${id}/start/`),
  complete: (id: string, d?: any) => api.post(`/tasks/${id}/complete/`, d),
  checklist: (id: string, d: any) => api.post(`/tasks/${id}/checklist/`, d),
};

// ─── Rules Engine ─────────────────────────────────────────────────────
export const ruleDefinitionAPI = {
  list: (p?: any) => api.get("/rule-definitions/", { params: p }),
  create: (d: any) => api.post("/rule-definitions/", d),
  get: (id: string) => api.get(`/rule-definitions/${id}/`),
  update: (id: string, d: any) => api.patch(`/rule-definitions/${id}/`, d),
  delete: (id: string) => api.delete(`/rule-definitions/${id}/`),
  toggle: (id: string) => api.post(`/rule-definitions/${id}/toggle/`),
  test: (id: string, d: any) => api.post(`/rule-definitions/${id}/test/`, d),
};
export const ruleExecutionLogAPI = {
  list: (p?: any) => api.get("/rule-execution-logs/", { params: p }),
  get: (id: string) => api.get(`/rule-execution-logs/${id}/`),
};


// ═══════════════════════════════════════════════════════════════════════
// Phase 5 — AI Analytics Engine
// ═══════════════════════════════════════════════════════════════════════

// ─── AI Providers ─────────────────────────────────────────
export const providerAPI = {
  list: (p?: any) => api.get("/ai/providers/", { params: p }),
  create: (d: any) => api.post("/ai/providers/", d),
  get: (id: string) => api.get(`/ai/providers/${id}/`),
  update: (id: string, d: any) => api.patch(`/ai/providers/${id}/`, d),
  delete: (id: string) => api.delete(`/ai/providers/${id}/`),
  test: (d: any) => api.post("/ai/providers/test/", d),
  healthCheck: () => api.post("/ai/providers/health-check/"),
};

// ─── AI Analytics ─────────────────────────────────────────
export const aiAnalyticsAPI = {
  list: (p?: any) => api.get("/ai/analyses/", { params: p }),
  create: (d: any) => api.post("/ai/analyses/", d),
  get: (id: string) => api.get(`/ai/analyses/${id}/`),
  run: (d: any) => api.post("/ai/analyses/run/", d),
  compare: (ids: string[]) => api.post("/ai/analyses/compare/", { ids }),
};

// ─── AI Copilot ───────────────────────────────────────────
export const chatSessionAPI = {
  list: (p?: any) => api.get("/ai/chat-sessions/", { params: p }),
  create: (d: any) => api.post("/ai/chat-sessions/", d),
  get: (id: string) => api.get(`/ai/chat-sessions/${id}/`),
  update: (id: string, d: any) => api.patch(`/ai/chat-sessions/${id}/`, d),
  delete: (id: string) => api.delete(`/ai/chat-sessions/${id}/`),
  sendMessage: (id: string, d: any) => api.post(`/ai/chat-sessions/${id}/send_message/`, d),
  generateTitle: (id: string) => api.post(`/ai/chat-sessions/${id}/generate_title/`),
};
export const chatMessageAPI = {
  list: (p?: any) => api.get("/ai/chat-messages/", { params: p }),
  get: (id: string) => api.get(`/ai/chat-messages/${id}/`),
};

// ─── AI Predictions ───────────────────────────────────────
export const predictionModelAPI = {
  list: (p?: any) => api.get("/ai/prediction-models/", { params: p }),
  create: (d: any) => api.post("/ai/prediction-models/", d),
  get: (id: string) => api.get(`/ai/prediction-models/${id}/`),
  update: (id: string, d: any) => api.patch(`/ai/prediction-models/${id}/`, d),
  delete: (id: string) => api.delete(`/ai/prediction-models/${id}/`),
  train: (id: string) => api.post(`/ai/prediction-models/${id}/train/`),
  predict: (id: string, d?: any) => api.post(`/ai/prediction-models/${id}/predict/`, d),
};
export const predictionResultAPI = {
  list: (p?: any) => api.get("/ai/prediction-results/", { params: p }),
  get: (id: string) => api.get(`/ai/prediction-results/${id}/`),
};

// ─── RCA ──────────────────────────────────────────────────
export const rcaAPI = {
  list: (p?: any) => api.get("/ai/rca-analyses/", { params: p }),
  create: (d: any) => api.post("/ai/rca-analyses/", d),
  get: (id: string) => api.get(`/ai/rca-analyses/${id}/`),
};

// ─── Export Center ────────────────────────────────────────
export const exportJobAPI = {
  list: (p?: any) => api.get("/ai/export-jobs/", { params: p }),
  create: (d: any) => api.post("/ai/export-jobs/", d),
  get: (id: string) => api.get(`/ai/export-jobs/${id}/`),
  download: (id: string) => api.get(`/ai/export-jobs/${id}/download/`),
};
export const exportTemplateAPI = {
  list: (p?: any) => api.get("/ai/export-templates/", { params: p }),
  create: (d: any) => api.post("/ai/export-templates/", d),
  get: (id: string) => api.get(`/ai/export-templates/${id}/`),
  update: (id: string, d: any) => api.patch(`/ai/export-templates/${id}/`, d),
  delete: (id: string) => api.delete(`/ai/export-templates/${id}/`),
};

// ─── Report Engine ────────────────────────────────────────
export const reportTemplateAPI = {
  list: (p?: any) => api.get("/ai/report-templates/", { params: p }),
  create: (d: any) => api.post("/ai/report-templates/", d),
  get: (id: string) => api.get(`/ai/report-templates/${id}/`),
  update: (id: string, d: any) => api.patch(`/ai/report-templates/${id}/`, d),
  delete: (id: string) => api.delete(`/ai/report-templates/${id}/`),
};
export const reportScheduleAPI = {
  list: (p?: any) => api.get("/ai/report-schedules/", { params: p }),
  create: (d: any) => api.post("/ai/report-schedules/", d),
  get: (id: string) => api.get(`/ai/report-schedules/${id}/`),
  update: (id: string, d: any) => api.patch(`/ai/report-schedules/${id}/`, d),
  delete: (id: string) => api.delete(`/ai/report-schedules/${id}/`),
};

// ─── Share Center ─────────────────────────────────────────
export const shareLinkAPI = {
  list: (p?: any) => api.get("/ai/share-links/", { params: p }),
  create: (d: any) => api.post("/ai/share-links/", d),
  get: (id: string) => api.get(`/ai/share-links/${id}/`),
  delete: (id: string) => api.delete(`/ai/share-links/${id}/`),
};
