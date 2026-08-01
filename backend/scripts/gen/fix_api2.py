import os

ap = os.path.join("frontend", "src", "lib", "api.ts")
c = open(ap, "r", encoding="utf-8-sig").read()

# Find and replace Phase 2 section
old_start = "// ── Phase 2"
idx = c.find(old_start)

if idx == -1:
    # Try to find the corrupted content
    if "plcsAPI" in c:
        # Replace everything from plcsAPI onwards
        idx = c.find("export const plcsAPI")
    if idx == -1:
        print("Cannot find Phase 2 section. Writing full content.")
        # Just append
        pass
    else:
        c = c[:idx]

if idx != -1:
    c = c[:idx]

c += """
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
"""
open(ap, "w", encoding="utf-8").write(c)
print("api.ts rewritten successfully!")
