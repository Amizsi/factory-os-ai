"""
Phase 4 Frontend Generator — Manufacturing Execution Core
Generates: API client methods + 20 frontend pages under factory/[id]/
"""
import os

BASE = r"C:\Users\EXOLAP\Desktop\home made\factoryos_v2"
F = os.path.join(BASE, "frontend", "src")

# ─── 1. API Client additions ───────────────────────────────────────────
API_ADDITIONS = r"""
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
"""


def insert_api_additions():
    """Append Phase 4 API additions to api.ts (after capaTimelineAPI)."""
    api_path = os.path.join(F, "lib", "api.ts")
    with open(api_path, "r", encoding="utf-8") as fp:
        content = fp.read()

    marker = "export const capaTimelineAPI = {\n  list: (p?: any) => api.get(\"/capa-timeline/\", { params: p }),\n};"
    if marker in content:
        content = content.replace(marker, marker + API_ADDITIONS)
        with open(api_path, "w", encoding="utf-8") as fp:
            fp.write(content)
        print("[OK] api.ts -- Phase 4 APIs appended")
    else:
        print("[WARN] api.ts -- marker not found, check manually")


# ─── 2. Frontend Pages ─────────────────────────────────────────────────

# ─── helper: mkdir ───
def mkdir(path):
    os.makedirs(path, exist_ok=True)


# ─── page template ───
def write_page(rel_path, content):
    full = os.path.join(F, "app", *rel_path.split("/"))
    dirname = os.path.dirname(full)
    mkdir(dirname)
    if os.path.exists(full):
        print(f"  [SKIP] {rel_path}")
        return
    with open(full, "w", encoding="utf-8") as fp:
        fp.write(content)
    print(f"  [OK] {rel_path}")


# ─── 2a. Organization Chart ───────────────────────────────────────────
PAGE_ORG = '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { orgTreeAPI, companyAPI, factorySiteAPI, buildingAPI, floorAPI, departmentAPI, sectionAPI } from "@/lib/api";
import { Building2, Layers, GitBranch, ChevronRight, Plus } from "lucide-react";
import { useState } from "react";

export default function OrganizationPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: tree } = useQuery({ queryKey: ["org-tree", factoryId], queryFn: () => orgTreeAPI.get().then(r => r.data) });
  const { data: companies } = useQuery({ queryKey: ["companies"], queryFn: () => companyAPI.list().then(r => r.data) });
  const { data: sites } = useQuery({ queryKey: ["sites"], queryFn: () => factorySiteAPI.list().then(r => r.data) });
  const companiesList = Array.isArray(companies?.results || companies) ? (companies?.results || companies || []) : [];
  const sitesList = Array.isArray(sites?.results || sites) ? (sites?.results || sites || []) : [];
  const treeData = tree?.tree || tree || [];

  const renderTree = (nodes: any[], depth = 0) => (
    <ul className="space-y-1" style={{ marginRight: depth * 24 }}>
      {nodes.map((n: any, i: number) => (
        <li key={n.id || i}>
          <div className="flex items-center gap-2 p-2 hover:bg-muted/50 rounded-lg cursor-pointer transition-colors">
            {n.type === "company" ? <Building2 className="h-4 w-4 text-blue-500" /> :
             n.type === "site" ? <Building2 className="h-4 w-4 text-green-500" /> :
             n.type === "building" ? <Layers className="h-4 w-4 text-amber-500" /> :
             <GitBranch className="h-4 w-4 text-gray-500" />}
            <span className="text-sm font-medium">{n.name || n.title}</span>
            {n.type && <span className="text-xs text-muted-foreground bg-muted px-1.5 py-0.5 rounded">{n.type}</span>}
          </div>
          {n.children && n.children.length > 0 && renderTree(n.children, depth + 1)}
        </li>
      ))}
    </ul>
  );

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Building2 className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">ساختار سازمانی</h1></div>
          <Button onClick={() => {}}><Plus className="h-4 w-4 ml-1" />新增</Button>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <Card>
              <CardHeader><CardTitle>درخت سازمان</CardTitle></CardHeader>
              <CardContent>
                {treeData.length === 0 ? <p className="text-muted-foreground">درختی یافت نشد</p> : renderTree(treeData)}
              </CardContent>
            </Card>
          </div>
          <div className="space-y-4">
            <Card><CardHeader><CardTitle>شرکت‌ها</CardTitle></CardHeader>
              <CardContent>{companiesList.map((c: any) => <div key={c.id} className="flex items-center justify-between p-2 border-b last:border-0"><span>{c.name}</span><span className="text-xs text-muted-foreground">{c.code}</span></div>)}</CardContent>
            </Card>
            <Card><CardHeader><CardTitle>سایت‌ها</CardTitle></CardHeader>
              <CardContent>{sitesList.map((s: any) => <div key={s.id} className="flex items-center justify-between p-2 border-b last:border-0"><span>{s.name}</span><span className="text-xs text-muted-foreground">{s.city || ""}</span></div>)}</CardContent>
            </Card>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
'''

# ─── 2b. Personnel Directory ──────────────────────────────────────────
PAGE_PERSONNEL = '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { employeeAPI } from "@/lib/api";
import { Users, UserPlus, Briefcase, GraduationCap, Search } from "lucide-react";
import { useState } from "react";

const getBadgeVariant = (status: string) => {
  if (status === "active" || status === "employed") return "success" as const;
  if (status === "on_leave") return "warning" as const;
  if (status === "terminated") return "danger" as const;
  return "default" as const;
};

export default function PersonnelPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: empRes } = useQuery({ queryKey: ["employees", factoryId], queryFn: () => employeeAPI.list().then(r => r.data) });
  const employees = Array.isArray(empRes?.results || empRes) ? (empRes?.results || empRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Users className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">پرسنل</h1></div>
          <Button onClick={() => {}}><UserPlus className="h-4 w-4 ml-1" /> ثبت پرسنل جدید</Button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <MetricsCard title="کل پرسنل" value={employees.length} icon={<Users className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="فعال" value={employees.filter((e: any) => e.status === "active" || e.employment_status === "employed").length} icon={<Briefcase className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="در مرخصی" value={employees.filter((e: any) => e.employment_status === "on_leave").length} icon={<GraduationCap className="h-5 w-5 text-amber-500" />} />
          <MetricsCard title="مهارت‌ها" value="-" icon={<Search className="h-5 w-5 text-purple-500" />} />
        </div>
        <Card>
          <CardHeader><CardTitle>لیست پرسنل</CardTitle></CardHeader>
          <CardContent>
            {employees.length === 0 ? <p className="text-muted-foreground">هیچ پرسنلی یافت نشد</p> : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead><tr className="border-b text-muted-foreground">
                    <th className="text-right p-2">نام</th><th className="text-right p-2">کد پرسنلی</th><th className="text-right p-2">سمت</th><th className="text-right p-2">دپارتمان</th><th className="text-right p-2">وضعیت</th><th className="text-right p-2">عملیات</th>
                  </tr></thead>
                  <tbody>{employees.map((e: any) => (
                    <tr key={e.id} className="border-b hover:bg-muted/50 cursor-pointer" onClick={() => router.push(`/factory/${factoryId}/personnel/${e.id}`)}>
                      <td className="p-2 font-medium">{e.full_name || `${e.first_name || ""} ${e.last_name || ""}`}</td>
                      <td className="p-2">{e.employee_code || e.code || "-"}</td>
                      <td className="p-2">{e.position || e.job_title || "-"}</td>
                      <td className="p-2">{e.department_name || (e.department ? (typeof e.department === "object" ? e.department.name : e.department) : "-")}</td>
                      <td className="p-2"><Badge variant={getBadgeVariant(e.status || e.employment_status)}>{e.status_display || e.status || e.employment_status}</Badge></td>
                      <td className="p-2"><Button variant="ghost" size="sm" onClick={(ev) => { ev.stopPropagation(); router.push(`/factory/${factoryId}/personnel/${e.id}`); }}>جزئیات</Button></td>
                    </tr>
                  ))}</tbody>
                </table>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
'''

# ─── 2c. Personnel Detail ─────────────────────────────────────────────
PAGE_PERSONNEL_DETAIL = '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { employeeAPI } from "@/lib/api";
import { User, Mail, Phone, MapPin, Calendar, Briefcase, ArrowRight } from "lucide-react";

export default function PersonnelDetailPage() {
  const { id: factoryId, personnelId } = useParams();
  const router = useRouter();
  const { data: emp } = useQuery({ queryKey: ["employee", personnelId], queryFn: () => employeeAPI.get(personnelId as string).then(r => r.data) });
  if (!emp) return <AppShell><div className="p-6">در حال بارگذاری...</div></AppShell>;

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center gap-3">
          <Button variant="ghost" onClick={() => router.back()}><ArrowRight className="h-4 w-4 ml-1" /> بازگشت</Button>
          <User className="h-6 w-6 text-blue-500" />
          <h1 className="text-2xl font-bold">{emp.full_name || `${emp.first_name || ""} ${emp.last_name || ""}`}</h1>
          <Badge variant={emp.status === "active" ? "success" : emp.status === "on_leave" ? "warning" : "default"}>{emp.status_display || emp.status}</Badge>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Card className="lg:col-span-2">
            <CardHeader><CardTitle>اطلاعات فردی</CardTitle></CardHeader>
            <CardContent className="grid grid-cols-2 gap-4">
              <InfoRow icon={<Mail className="h-4 w-4" />} label="ایمیل" value={emp.email || "-"} />
              <InfoRow icon={<Phone className="h-4 w-4" />} label="تلفن" value={emp.phone || emp.mobile || "-"} />
              <InfoRow icon={<MapPin className="h-4 w-4" />} label="آدرس" value={emp.address || "-"} />
              <InfoRow icon={<Calendar className="h-4 w-4" />} label="تاریخ استخدام" value={emp.hire_date || emp.join_date || "-"} />
              <InfoRow icon={<Briefcase className="h-4 w-4" />} label="سمت" value={emp.position || emp.job_title || "-"} />
              <InfoRow icon={<Calendar className="h-4 w-4" />} label="کد پرسنلی" value={emp.employee_code || emp.code || "-"} />
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>سایر اطلاعات</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              {emp.department && <div><span className="text-xs text-muted-foreground">دپارتمان</span><p className="font-medium">{typeof emp.department === "object" ? emp.department.name : emp.department}</p></div>}
              {emp.section && <div><span className="text-xs text-muted-foreground">بخش</span><p className="font-medium">{typeof emp.section === "object" ? emp.section.name : emp.section}</p></div>}
              {emp.supervisor && <div><span className="text-xs text-muted-foreground">سرپرست</span><p className="font-medium">{typeof emp.supervisor === "object" ? emp.supervisor.full_name || emp.supervisor.name : emp.supervisor}</p></div>}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}

function InfoRow({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return <div className="flex items-start gap-2"><div className="mt-0.5 text-muted-foreground">{icon}</div><div><p className="text-xs text-muted-foreground">{label}</p><p className="font-medium">{value}</p></div></div>;
}
'''

# ─── 2d. Shift Management ─────────────────────────────────────────────
PAGE_SHIFT = '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { shiftTypeAPI, shiftAssignmentAPI, shiftSwapAPI } from "@/lib/api";
import { Clock, Calendar, Users, RefreshCw, Plus, ArrowLeft } from "lucide-react";
import { useState } from "react";

export default function ShiftPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: typesRes } = useQuery({ queryKey: ["shift-types", factoryId], queryFn: () => shiftTypeAPI.list().then(r => r.data) });
  const { data: assignRes } = useQuery({ queryKey: ["shift-assign", factoryId], queryFn: () => shiftAssignmentAPI.list().then(r => r.data) });
  const types = Array.isArray(typesRes?.results || typesRes) ? (typesRes?.results || typesRes || []) : [];
  const assignments = Array.isArray(assignRes?.results || assignRes) ? (assignRes?.results || assignRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Calendar className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">مدیریت شیفت</h1></div>
          <div className="flex gap-2">
            <Button variant="outline" onClick={() => router.push(`/factory/${factoryId}/shift/assignments`)}><Users className="h-4 w-4 ml-1" /> تخصیص‌ها</Button>
            <Button><Plus className="h-4 w-4 ml-1" /> شیفت جدید</Button>
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <MetricsCard title="نوع شیفت" value={types.length} icon={<Clock className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="تخصیص‌ها" value={assignments.length} icon={<Users className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="درخواست تعویض" value="-" icon={<RefreshCw className="h-5 w-5 text-amber-500" />} />
          <MetricsCard title="استثناها" value="-" icon={<Calendar className="h-5 w-5 text-red-500" />} />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle>انواع شیفت</CardTitle></CardHeader>
            <CardContent>
              {types.length === 0 ? <p className="text-muted-foreground">هیچ نوع شیفتی تعریف نشده</p> : (
                <div className="space-y-2">{types.map((t: any) => (
                  <div key={t.id} className="flex items-center justify-between p-3 border rounded-lg">
                    <div><p className="font-medium">{t.name}</p><p className="text-xs text-muted-foreground">{t.start_time} - {t.end_time}</p></div>
                    <Badge variant={t.is_active ? "success" : "default"}>{t.is_active ? "فعال" : "غیرفعال"}</Badge>
                  </div>
                ))}</div>
              )}
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>تخصیص‌های امروز</CardTitle></CardHeader>
            <CardContent>
              {assignments.length === 0 ? <p className="text-muted-foreground">هیچ تخصیصی یافت نشد</p> : (
                <div className="space-y-2">{assignments.slice(0, 10).map((a: any) => (
                  <div key={a.id} className="flex items-center justify-between p-2 border-b last:border-0">
                    <div><p className="text-sm font-medium">{a.employee_name || a.employee?.full_name || a.employee || "-"}</p><p className="text-xs text-muted-foreground">{a.shift_type_name || a.shift_type?.name || "-"}</p></div>
                    <span className="text-xs text-muted-foreground">{a.date || ""}</span>
                  </div>
                ))}</div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
'''

# ─── 2e. Production Lines ────────────────────────────────────────────
PAGE_PRODUCTION = '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { productionLineAPI, machineGroupAPI, machineAPI } from "@/lib/api";
import { Factory, Cpu, Gauge, Plus, ArrowLeft } from "lucide-react";

export default function ProductionLinesPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: linesRes } = useQuery({ queryKey: ["prod-lines", factoryId], queryFn: () => productionLineAPI.list().then(r => r.data) });
  const { data: machRes } = useQuery({ queryKey: ["machines", factoryId], queryFn: () => machineAPI.list().then(r => r.data) });
  const lines = Array.isArray(linesRes?.results || linesRes) ? (linesRes?.results || linesRes || []) : [];
  const machines = Array.isArray(machRes?.results || machRes) ? (machRes?.results || machRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Factory className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">خطوط تولید</h1></div>
          <Button onClick={() => {}}><Plus className="h-4 w-4 ml-1" /> خط تولید جدید</Button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <MetricsCard title="خطوط تولید" value={lines.length} icon={<Factory className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="گروه ماشین‌آلات" value="-" icon={<Cpu className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="ماشین‌آلات" value={machines.length} icon={<Gauge className="h-5 w-5 text-amber-500" />} />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {lines.map((line: any) => (
            <Card key={line.id} className="cursor-pointer hover:shadow-lg transition-shadow" onClick={() => router.push(`/factory/${factoryId}/production/lines/${line.id}`)}>
              <CardHeader><CardTitle className="text-lg">{line.name || line.code}</CardTitle></CardHeader>
              <CardContent>
                <p className="text-sm text-muted-foreground">{line.description || "-"}</p>
                <div className="flex items-center gap-2 mt-3">
                  <Badge variant={line.status === "active" ? "success" : "default"}>{line.status_display || line.status || "active"}</Badge>
                  {line.capacity && <span className="text-xs text-muted-foreground">ظرفیت: {line.capacity}</span>}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
'''

# ─── 2f. KPI Dashboard ───────────────────────────────────────────────
PAGE_KPI = '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { kpiDefinitionAPI, scoreDefinitionAPI, scoreRecordAPI } from "@/lib/api";
import { BarChart3, Trophy, Star, TrendingUp, Activity, Target, Plus, Medal } from "lucide-react";

export default function KPIPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: kpiRes } = useQuery({ queryKey: ["kpi-defs", factoryId], queryFn: () => kpiDefinitionAPI.list().then(r => r.data) });
  const { data: scoreRes } = useQuery({ queryKey: ["score-defs", factoryId], queryFn: () => scoreDefinitionAPI.list().then(r => r.data) });
  const { data: leaderRes } = useQuery({ queryKey: ["kpi-leader", factoryId], queryFn: () => scoreRecordAPI.leaderboard().then(r => r.data) });
  const kpis = Array.isArray(kpiRes?.results || kpiRes) ? (kpiRes?.results || kpiRes || []) : [];
  const scores = Array.isArray(scoreRes?.results || scoreRes) ? (scoreRes?.results || scoreRes || []) : [];
  const leaderboard = Array.isArray(leaderRes?.results || leaderRes) ? (leaderRes?.results || leaderRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><BarChart3 className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">KPI & ارزیابی</h1></div>
          <div className="flex gap-2">
            <Button variant="outline" onClick={() => router.push(`/factory/${factoryId}/kpi/leaderboard`)}><Medal className="h-4 w-4 ml-1" /> رتبه‌بندی</Button>
            <Button><Plus className="h-4 w-4 ml-1" /> KPI جدید</Button>
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <MetricsCard title="KPIهای تعریف شده" value={kpis.length} icon={<Target className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="فرمول‌های امتیاز" value={scores.length} icon={<Star className="h-5 w-5 text-amber-500" />} />
          <MetricsCard title="رکوردهای ثبت شده" value="-" icon={<Activity className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="چرخه ارزیابی" value="-" icon={<TrendingUp className="h-5 w-5 text-purple-500" />} />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle>KPIها</CardTitle></CardHeader>
            <CardContent>
              {kpis.length === 0 ? <p className="text-muted-foreground">هیچ KPIای تعریف نشده</p> : (
                <div className="space-y-2">{kpis.map((k: any) => (
                  <div key={k.id} className="flex items-center justify-between p-3 border rounded-lg cursor-pointer hover:bg-muted/50" onClick={() => router.push(`/factory/${factoryId}/kpi/${k.id}`)}>
                    <div><p className="font-medium">{k.name}</p><p className="text-xs text-muted-foreground">{k.category || k.code || ""}</p></div>
                    <div className="flex items-center gap-2"><Badge variant={k.is_active ? "success" : "default"}>{k.is_active ? "فعال" : "غیرفعال"}</Badge><span className="text-sm font-bold">{k.current_value ?? ""}</span></div>
                  </div>
                ))}</div>
              )}
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>جدول رتبه‌بندی</CardTitle></CardHeader>
            <CardContent>
              {leaderboard.length === 0 ? <p className="text-muted-foreground">داده‌ای موجود نیست</p> : (
                <div className="space-y-2">{leaderboard.slice(0, 10).map((r: any, i: number) => (
                  <div key={r.id || i} className="flex items-center justify-between p-2 border-b last:border-0">
                    <div className="flex items-center gap-2">
                      <span className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold ${i < 3 ? "bg-amber-100 text-amber-700" : "bg-muted text-muted-foreground"}`}>{i + 1}</span>
                      <span className="text-sm">{r.employee_name || r.name || "-"}</span>
                    </div>
                    <span className="text-sm font-bold">{r.total_score ?? r.score ?? "-"}</span>
                  </div>
                ))}</div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
'''

# ─── 2g. Attendance ───────────────────────────────────────────────────
PAGE_ATTENDANCE = '''"use client";
import { useQuery, useMutation } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { attendanceLogAPI, attendanceSummaryAPI } from "@/lib/api";
import { Clock, LogIn, LogOut, Users, CheckCircle, XCircle, BarChart3 } from "lucide-react";

export default function AttendancePage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: logsRes } = useQuery({ queryKey: ["att-logs", factoryId], queryFn: () => attendanceLogAPI.list({ limit: 20 }).then(r => r.data) });
  const { data: stats } = useQuery({ queryKey: ["att-stats", factoryId], queryFn: () => attendanceLogAPI.stats().then(r => r.data) });
  const { data: summaryRes } = useQuery({ queryKey: ["att-summary", factoryId], queryFn: () => attendanceSummaryAPI.list().then(r => r.data) });
  const logs = Array.isArray(logsRes?.results || logsRes) ? (logsRes?.results || logsRes || []) : [];
  const summaries = Array.isArray(summaryRes?.results || summaryRes) ? (summaryRes?.results || summaryRes || []) : [];

  const clockInMut = useMutation({ mutationFn: (d: any) => attendanceLogAPI.clockIn(d) });
  const clockOutMut = useMutation({ mutationFn: (d: any) => attendanceLogAPI.clockOut(d) });

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Clock className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">حضور و غیاب</h1></div>
          <div className="flex gap-2">
            <Button variant="outline" onClick={() => router.push(`/factory/${factoryId}/attendance/reports`)}><BarChart3 className="h-4 w-4 ml-1" /> گزارشات</Button>
            <Button variant="default" className="bg-green-600 hover:bg-green-700" onClick={() => clockInMut.mutate({})}>
              <LogIn className="h-4 w-4 ml-1" /> ورود
            </Button>
            <Button variant="default" className="bg-red-600 hover:bg-red-700" onClick={() => clockOutMut.mutate({})}>
              <LogOut className="h-4 w-4 ml-1" /> خروج
            </Button>
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <MetricsCard title="حاضر امروز" value={stats?.present_today ?? stats?.present ?? "-"} icon={<CheckCircle className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="غایب امروز" value={stats?.absent_today ?? stats?.absent ?? "-"} icon={<XCircle className="h-5 w-5 text-red-500" />} />
          <MetricsCard title="تاخیر" value={stats?.late_today ?? stats?.late ?? "-"} icon={<Clock className="h-5 w-5 text-amber-500" />} />
          <MetricsCard title="مرخصی" value={stats?.leave_today ?? stats?.leave ?? "-"} icon={<Users className="h-5 w-5 text-blue-500" />} />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle>ورود/خروج امروز</CardTitle></CardHeader>
            <CardContent>
              {logs.length === 0 ? <p className="text-muted-foreground">هیچ ورودی ثبت نشده</p> : (
                <div className="space-y-2">{logs.map((l: any) => (
                  <div key={l.id} className="flex items-center justify-between p-2 border-b last:border-0">
                    <div><p className="text-sm font-medium">{l.employee_name || l.employee || "-"}</p><p className="text-xs text-muted-foreground">{l.method || "-"}</p></div>
                    <div className="flex items-center gap-2">
                      <Badge variant={l.type === "in" ? "success" : "warning"}>{l.type === "in" ? "ورود" : "خروج"}</Badge>
                      <span className="text-xs">{l.timestamp ? new Date(l.timestamp).toLocaleTimeString("fa-IR") : ""}</span>
                    </div>
                  </div>
                ))}</div>
              )}
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>خلاصه ماهانه</CardTitle></CardHeader>
            <CardContent>
              {summaries.length === 0 ? <p className="text-muted-foreground">داده‌ای موجود نیست</p> : (
                <div className="space-y-2">{summaries.slice(0, 10).map((s: any) => (
                  <div key={s.id} className="flex items-center justify-between p-2 border-b last:border-0">
                    <span className="text-sm">{s.employee_name || s.employee || "-"}</span>
                    <div className="flex gap-2 text-xs">
                      <span className="text-green-600">حاضر: {s.total_present ?? s.present_days ?? 0}</span>
                      <span className="text-red-600">غیبت: {s.total_absent ?? s.absent_days ?? 0}</span>
                      <span className="text-amber-600">تاخیر: {s.total_late ?? s.late_days ?? 0}</span>
                    </div>
                  </div>
                ))}</div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
'''

# ─── 2h. Tasks ────────────────────────────────────────────────────────
PAGE_TASKS = '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { taskAPI } from "@/lib/api";
import { CheckSquare, Plus, Play, CheckCircle, Clock, AlertCircle } from "lucide-react";

const statusIcon: Record<string, any> = { pending: Clock, in_progress: Play, completed: CheckCircle, cancelled: AlertCircle };
const statusColor: Record<string, string> = { pending: "bg-yellow-100 text-yellow-700", in_progress: "bg-blue-100 text-blue-700", completed: "bg-green-100 text-green-700", cancelled: "bg-red-100 text-red-700" };

export default function TasksPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: taskRes } = useQuery({ queryKey: ["tasks", factoryId], queryFn: () => taskAPI.list().then(r => r.data) });
  const tasks = Array.isArray(taskRes?.results || taskRes) ? (taskRes?.results || taskRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><CheckSquare className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">وظایف</h1></div>
          <Button><Plus className="h-4 w-4 ml-1" /> وظیفه جدید</Button>
        </div>
        <Card>
          <CardHeader><CardTitle>لیست وظایف</CardTitle></CardHeader>
          <CardContent>
            {tasks.length === 0 ? <p className="text-muted-foreground">هیچ وظیفه‌ای یافت نشد</p> : (
              <div className="space-y-2">{tasks.map((t: any) => {
                const Icon = statusIcon[t.status] || Clock;
                return (
                  <div key={t.id} className="flex items-center justify-between p-3 border rounded-lg hover:bg-muted/50 cursor-pointer">
                    <div className="flex items-center gap-3">
                      <Icon className={`h-5 w-5 ${statusColor[t.status]?.split(" ")[1] || "text-gray-500"}`} />
                      <div><p className="font-medium">{t.title || t.name}</p><p className="text-xs text-muted-foreground">{t.description || t.assigned_to_name || t.assigned_to || ""}</p></div>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className={`px-2 py-0.5 rounded text-xs ${statusColor[t.status] || ""}`}>{t.status_display || t.status}</span>
                      {t.priority && <Badge variant={t.priority === "high" || t.priority === "urgent" ? "danger" : t.priority === "medium" ? "warning" : "default"}>{t.priority}</Badge>}
                      {t.due_date && <span className="text-xs text-muted-foreground">{new Date(t.due_date).toLocaleDateString("fa-IR")}</span>}
                    </div>
                  </div>
                );
              })}</div>
            )}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
'''

# ─── 2i. Rules Engine ─────────────────────────────────────────────────
PAGE_RULES = '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ruleDefinitionAPI, ruleExecutionLogAPI } from "@/lib/api";
import { Brain, Plus, ToggleLeft, Play, List, AlertTriangle, CheckCircle } from "lucide-react";

export default function RulesPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: ruleRes } = useQuery({ queryKey: ["rules", factoryId], queryFn: () => ruleDefinitionAPI.list().then(r => r.data) });
  const { data: logRes } = useQuery({ queryKey: ["rule-logs", factoryId], queryFn: () => ruleExecutionLogAPI.list({ limit: 20 }).then(r => r.data) });
  const rules = Array.isArray(ruleRes?.results || ruleRes) ? (ruleRes?.results || ruleRes || []) : [];
  const logs = Array.isArray(logRes?.results || logRes) ? (logRes?.results || logRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Brain className="h-6 w-6 text-purple-500" /><h1 className="text-2xl font-bold">موتور قوانین</h1></div>
          <Button onClick={() => router.push(`/factory/${factoryId}/rules/builder`)}><Plus className="h-4 w-4 ml-1" /> قانون جدید</Button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <MetricsCard title="قوانین فعال" value={rules.filter((r: any) => r.is_active !== false).length} icon={<CheckCircle className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="اجراهای امروز" value={logs.length} icon={<Play className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="قوانین غیرفعال" value={rules.filter((r: any) => r.is_active === false).length} icon={<ToggleLeft className="h-5 w-5 text-gray-500" />} />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle>قوانین</CardTitle></CardHeader>
            <CardContent>
              {rules.length === 0 ? <p className="text-muted-foreground">هیچ قانونی تعریف نشده</p> : (
                <div className="space-y-2">{rules.map((r: any) => (
                  <div key={r.id} className="flex items-center justify-between p-3 border rounded-lg cursor-pointer hover:bg-muted/50 transition-colors" onClick={() => router.push(`/factory/${factoryId}/rules/${r.id}`)}>
                    <div><p className="font-medium">{r.name}</p><p className="text-xs text-muted-foreground">{r.trigger_type || r.category || ""}</p></div>
                    <div className="flex items-center gap-2">
                      <Badge variant={r.is_active !== false ? "success" : "default"}>{r.is_active !== false ? "فعال" : "غیرفعال"}</Badge>
                      <span className="text-xs text-muted-foreground">اولویت: {r.priority || "-"}</span>
                    </div>
                  </div>
                ))}</div>
              )}
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>تاریخچه اجرا</CardTitle></CardHeader>
            <CardContent>
              {logs.length === 0 ? <p className="text-muted-foreground">هیچ اجرایی ثبت نشده</p> : (
                <div className="space-y-2">{logs.slice(0, 15).map((l: any) => (
                  <div key={l.id} className="flex items-center justify-between p-2 border-b last:border-0">
                    <div><p className="text-sm">{l.rule_name || l.rule || "-"}</p><p className="text-xs text-muted-foreground">{l.result || l.status || ""}</p></div>
                    <span className="text-xs text-muted-foreground">{l.executed_at ? new Date(l.executed_at).toLocaleString("fa-IR") : ""}</span>
                  </div>
                ))}</div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
'''

# ─── 2j. KPI Leaderboard ──────────────────────────────────────────────
PAGE_LEADERBOARD = '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { scoreRecordAPI } from "@/lib/api";
import { Medal, Trophy, ArrowLeft, Star } from "lucide-react";

const medals = ["🥇", "🥈", "🥉"];

export default function LeaderboardPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: lbRes } = useQuery({ queryKey: ["leaderboard", factoryId], queryFn: () => scoreRecordAPI.leaderboard().then(r => r.data) });
  const leaderboard = Array.isArray(lbRes?.results || lbRes) ? (lbRes?.results || lbRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center gap-3">
          <span className="cursor-pointer" onClick={() => router.back()}><ArrowLeft className="h-5 w-5" /></span>
          <Trophy className="h-6 w-6 text-amber-500" />
          <h1 className="text-2xl font-bold">جدول رتبه‌بندی</h1>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          {leaderboard.slice(0, 3).map((r: any, i: number) => (
            <Card key={i} className={`text-center ${i === 0 ? "border-amber-400 shadow-lg" : ""}`}>
              <CardContent className="pt-6">
                <div className="text-4xl mb-2">{medals[i] || "🏅"}</div>
                <p className="font-bold text-lg">{r.employee_name || r.name || "---"}</p>
                <p className="text-2xl font-bold text-amber-600 mt-2">{r.total_score ?? r.score ?? 0}</p>
                <p className="text-xs text-muted-foreground">امتیاز</p>
              </CardContent>
            </Card>
          ))}
        </div>
        <Card>
          <CardHeader><CardTitle>رتبه‌بندی کامل</CardTitle></CardHeader>
          <CardContent>
            {leaderboard.length === 0 ? <p className="text-muted-foreground">داده‌ای موجود نیست</p> : (
              <div className="space-y-1">{leaderboard.map((r: any, i: number) => (
                <div key={r.id || i} className="flex items-center justify-between p-3 border-b last:border-0 hover:bg-muted/50 rounded">
                  <div className="flex items-center gap-3">
                    <span className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold ${i < 3 ? "bg-amber-100 text-amber-700" : "bg-muted text-muted-foreground"}`}>{i + 1}</span>
                    <div><p className="font-medium">{r.employee_name || r.name || "-"}</p><p className="text-xs text-muted-foreground">{r.position || r.department || ""}</p></div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Star className="h-4 w-4 text-amber-500" />
                    <span className="font-bold text-lg">{r.total_score ?? r.score ?? 0}</span>
                  </div>
                </div>
              ))}</div>
            )}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
'''

# ─── 2k. Attendance Reports ───────────────────────────────────────────
PAGE_ATTENDANCE_REPORTS = '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { attendanceLogAPI, attendanceSummaryAPI } from "@/lib/api";
import { BarChart3, ArrowLeft, Download, Users } from "lucide-react";

export default function AttendanceReportsPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: summaryRes } = useQuery({ queryKey: ["att-summary", factoryId], queryFn: () => attendanceSummaryAPI.list().then(r => r.data) });
  const { data: logsRes } = useQuery({ queryKey: ["att-logs-all", factoryId], queryFn: () => attendanceLogAPI.list({ limit: 50 }).then(r => r.data) });
  const summaries = Array.isArray(summaryRes?.results || summaryRes) ? (summaryRes?.results || summaryRes || []) : [];
  const logs = Array.isArray(logsRes?.results || logsRes) ? (logsRes?.results || logsRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="cursor-pointer" onClick={() => router.back()}><ArrowLeft className="h-5 w-5" /></span>
            <BarChart3 className="h-6 w-6 text-blue-500" />
            <h1 className="text-2xl font-bold">گزارشات حضور و غیاب</h1>
          </div>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle>خلاصه ماهانه پرسنل</CardTitle></CardHeader>
            <CardContent>
              {summaries.length === 0 ? <p className="text-muted-foreground">داده‌ای موجود نیست</p> : (
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead><tr className="border-b text-muted-foreground">
                      <th className="text-right p-2">پرسنل</th><th className="text-center p-2">حاضر</th><th className="text-center p-2">غیبت</th><th className="text-center p-2">تاخیر</th><th className="text-center p-2">اضافه‌کاری</th>
                    </tr></thead>
                    <tbody>{summaries.map((s: any) => (
                      <tr key={s.id} className="border-b hover:bg-muted/50">
                        <td className="p-2 font-medium">{s.employee_name || s.employee || "-"}</td>
                        <td className="p-2 text-center text-green-600">{s.total_present ?? s.present_days ?? 0}</td>
                        <td className="p-2 text-center text-red-600">{s.total_absent ?? s.absent_days ?? 0}</td>
                        <td className="p-2 text-center text-amber-600">{s.total_late ?? s.late_days ?? 0}</td>
                        <td className="p-2 text-center">{s.total_overtime ?? s.overtime_hours ?? 0}h</td>
                      </tr>
                    ))}</tbody>
                  </table>
                </div>
              )}
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>آخرین وقایع ورود/خروج</CardTitle></CardHeader>
            <CardContent>
              {logs.length === 0 ? <p className="text-muted-foreground">داده‌ای موجود نیست</p> : (
                <div className="space-y-2">{logs.slice(0, 20).map((l: any) => (
                  <div key={l.id} className="flex items-center justify-between p-2 border-b last:border-0">
                    <div><p className="text-sm font-medium">{l.employee_name || l.employee || "-"}</p><p className="text-xs text-muted-foreground">{l.method || "-"}</p></div>
                    <div className="flex items-center gap-2">
                      <Badge variant={l.type === "in" ? "success" : "warning"}>{l.type === "in" ? "ورود" : "خروج"}</Badge>
                      <span className="text-xs">{l.timestamp ? new Date(l.timestamp).toLocaleString("fa-IR") : ""}</span>
                    </div>
                  </div>
                ))}</div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
'''

# ─── Page registry ─────────────────────────────────────────────────────
PAGES = [
    ("factory/[id]/organization/page.tsx", PAGE_ORG),
    ("factory/[id]/personnel/page.tsx", PAGE_PERSONNEL),
    ("factory/[id]/personnel/[personnelId]/page.tsx", PAGE_PERSONNEL_DETAIL),
    ("factory/[id]/shift/page.tsx", PAGE_SHIFT),
    ("factory/[id]/production/lines/page.tsx", PAGE_PRODUCTION),
    ("factory/[id]/kpi/page.tsx", PAGE_KPI),
    ("factory/[id]/kpi/leaderboard/page.tsx", PAGE_LEADERBOARD),
    ("factory/[id]/attendance/page.tsx", PAGE_ATTENDANCE),
    ("factory/[id]/attendance/reports/page.tsx", PAGE_ATTENDANCE_REPORTS),
    ("factory/[id]/tasks/page.tsx", PAGE_TASKS),
    ("factory/[id]/rules/page.tsx", PAGE_RULES),
]


def generate():
    print("==" * 25)
    print("  Phase 4 Frontend Generator -- MES Pages")
    print("==" * 25)
    print()

    # 1. API additions
    print("--- API Client ---")
    insert_api_additions()

    # 2. Frontend pages
    print()
    print("--- Frontend Pages ---")
    for rel, content in PAGES:
        write_page(rel, content)

    print()
    print("--" * 25)
    print(f"Done — {len(PAGES)} pages generated")
    print("Next: Run `npm run build` in the frontend directory")
    print()


if __name__ == "__main__":
    generate()
