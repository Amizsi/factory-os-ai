# FactoryOS Phase 3 Frontend Generator
# Creates pages under frontend/src/app/factory/[id]/

import os

BASE = os.path.dirname(os.path.abspath(__file__))
PAGES_DIR = os.path.join(BASE, "frontend", "src", "app", "factory", "[id]")

HEADER = '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
'''

def write_page(path, content):
    full = os.path.join(PAGES_DIR, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    rel = os.path.relpath(full, BASE)
    print(f"  -> {rel} ({len(content)} chars)")

# ──────────────────────────────────────────────
# 1. ALARMS
# ──────────────────────────────────────────────
ALARM_DASHBOARD = HEADER + '''import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Button } from "@/components/ui/button";
import { alarmRulesAPI, alarmEventsAPI } from "@/lib/api";
import { Bell, AlertTriangle, CheckCircle, Activity, Settings, List, BarChart3 } from "lucide-react";

export default function AlarmDashboardPage() {
  const { id: factoryId } = useParams();
  const { data: dash } = useQuery({ queryKey: ["alarm-dash", factoryId], queryFn: () => alarmRulesAPI.dashboard().then(r => r.data) });
  const { data: stats } = useQuery({ queryKey: ["alarm-stats", factoryId], queryFn: () => alarmEventsAPI.stats().then(r => r.data) });
  const { data: events } = useQuery({ queryKey: ["alarm-events", factoryId], queryFn: () => alarmEventsAPI.timeline({ limit: 10 }).then(r => r.data) });
  const eventList = Array.isArray(events?.data || events) ? (events?.data || events || []) : [];
  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Bell className="h-6 w-6 text-red-500" /><h1 className="text-2xl font-bold">مرکز هشدار</h1></div>
          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={() => window.location.href = `/factory/${factoryId}/alarms/rules`}><Settings className="h-4 w-4" /> مدیریت قوانین</Button>
            <Button variant="outline" onClick={() => window.location.href = `/factory/${factoryId}/alarms/events`}><List className="h-4 w-4" /> رویدادها</Button>
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricsCard title="قوانین فعال" value={dash?.active_rules || 0} icon={<Settings className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="رویدادهای فعال" value={dash?.active_events || 0} icon={<AlertTriangle className="h-5 w-5 text-red-500" />} />
          <MetricsCard title="تأیید شده امروز" value={stats?.acknowledged || 0} icon={<CheckCircle className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="رفع شده امروز" value={stats?.resolved_today || 0} icon={<Activity className="h-5 w-5 text-gray-500" />} />
        </div>
        <Card>
          <CardHeader><CardTitle>رویدادهای اخیر</CardTitle></CardHeader>
          <CardContent>
            {eventList.length === 0 ? <p className="text-muted-foreground">هیچ رویدادی یافت نشد</p> : (
              <div className="space-y-2">{[...eventList].slice(0, 10).map((e: any) => (
                <div key={e.id} className="flex items-center justify-between p-2 border rounded-lg">
                  <div><span className={`px-2 py-0.5 rounded text-xs ${e.severity === "disaster" || e.severity === "critical" ? "bg-red-100 text-red-700" : e.severity === "high" ? "bg-orange-100 text-orange-700" : "bg-yellow-100 text-yellow-700"}`}>{e.severity_display}</span><span className="mr-2 text-sm">{e.message}</span></div>
                  <span className="text-xs text-muted-foreground">{e.fired_at ? new Date(e.fired_at).toLocaleString("fa-IR") : ""}</span>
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

ALARM_RULES = HEADER + '''import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { alarmRulesAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Plus, Power, PowerOff, BarChart3 } from "lucide-react";

export default function AlarmRulesPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({ queryKey: ["alarm-rules", factoryId, search], queryFn: () => alarmRulesAPI.list({ search }).then(r => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">قوانین هشدار</h1>
          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={() => window.location.href = `/factory/${factoryId}/alarms`}><BarChart3 className="h-4 w-4" /> داشبورد</Button>
            <Button onClick={() => window.location.href = `/factory/${factoryId}/alarms/rules/builder`}><Plus className="h-4 w-4" /> قانون جدید</Button>
          </div>
        </div>
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی قوانین..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/alarms/rules/${item.id}`}
          actions={null}
          columns={[
            { key: "name", title: "نام", render: (item: any) => <span className="font-medium">{item.name}</span> },
            { key: "severity", title: "شدت", render: (item: any) => {
              const colors: any = { disaster: "bg-red-600 text-white", critical: "bg-red-500 text-white", high: "bg-orange-500 text-white", medium: "bg-yellow-500", low: "bg-blue-500", info: "bg-gray-500" };
              return <Badge className={colors[item.severity] || ""}>{item.severity_display}</Badge>;
            }},
            { key: "category", title: "دسته", render: (item: any) => <span className="text-sm">{item.category_display}</span> },
            { key: "is_active", title: "وضعیت", render: (item: any) => item.is_active ? <Power className="h-4 w-4 text-green-500" /> : <PowerOff className="h-4 w-4 text-red-500" /> },
            { key: "trigger_count", title: "فعال‌سازی", render: (item: any) => <span className="text-sm">{item.trigger_count}</span> },
            { key: "created_at", title: "تاریخ", render: (item: any) => <span className="text-xs text-muted-foreground">{new Date(item.created_at).toLocaleDateString("fa-IR")}</span> },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

ALARM_RULE_BUILDER = HEADER + '''import { useMutation, useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { alarmRulesAPI } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ArrowRight, Plus, Trash2, Save } from "lucide-react";

export default function AlarmRuleBuilderPage() {
  const router = useRouter();
  const { id: factoryId } = useParams();
  const [name, setName] = useState("");
  const [code, setCode] = useState("");
  const [description, setDescription] = useState("");
  const [severity, setSeverity] = useState("medium");
  const [category, setCategory] = useState("threshold");
  const [source, setSource] = useState("tag");
  const [sourceId, setSourceId] = useState("");
  const [conditions, setConditions] = useState<any>({ operator: "AND", conditions: [] });
  const [actions, setActions] = useState<any[]>([]);
  const [isActive, setIsActive] = useState(true);

  const createMutation = useMutation({
    mutationFn: (d: any) => alarmRulesAPI.create(d),
    onSuccess: () => router.push(`/factory/${factoryId}/alarms/rules`),
  });

  const addCondition = () => {
    setConditions((prev: any) => ({ ...prev, conditions: [...prev.conditions, { field: "", operator: ">", value: "", type: "threshold" }] }));
  };

  const updateCondition = (idx: number, field: string, val: any) => {
    const updated = [...conditions.conditions];
    updated[idx] = { ...updated[idx], [field]: val };
    setConditions({ ...conditions, conditions: updated });
  };

  const removeCondition = (idx: number) => {
    setConditions({ ...conditions, conditions: conditions.conditions.filter((_: any, i: number) => i !== idx) });
  };

  const setOperator = (op: string) => setConditions({ ...conditions, operator: op });

  const handleSubmit = () => {
    createMutation.mutate({
      name, code, description, severity, category, source, source_id: sourceId,
      conditions, actions, is_active: isActive,
    });
  };

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><ArrowRight className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">ساخت قانون هشدار</h1></div>
          <Button onClick={handleSubmit} disabled={createMutation.isPending}><Save className="h-4 w-4" /> ذخیره قانون</Button>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-4">
            <Card>
              <CardHeader><CardTitle>اطلاعات پایه</CardTitle></CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div><label className="text-sm font-medium">نام قانون</label><Input value={name} onChange={e => setName(e.target.value)} placeholder="مثال: دمای بالای کوره" /></div>
                  <div><label className="text-sm font-medium">کد</label><Input value={code} onChange={e => setCode(e.target.value)} placeholder="furnace_high_temp" /></div>
                </div>
                <div><label className="text-sm font-medium">توضیحات</label><textarea className="w-full border rounded-md p-2 text-sm min-h-[80px]" value={description} onChange={e => setDescription(e.target.value)} placeholder="توضیحات قانون..." /></div>
                <div className="grid grid-cols-3 gap-4">
                  <div><label className="text-sm font-medium">شدت</label><select className="w-full border rounded-md p-2 text-sm" value={severity} onChange={e => setSeverity(e.target.value)}>{[
                    ["disaster","فاجعه"],["critical","بحرانی"],["high","بالا"],["medium","متوسط"],["low","کم"],["info","اطلاعاتی"]
                  ].map(([v,l]) => <option key={v} value={v}>{l}</option>)}</select></div>
                  <div><label className="text-sm font-medium">دسته</label><select className="w-full border rounded-md p-2 text-sm" value={category} onChange={e => setCategory(e.target.value)}>{[
                    ["threshold","آستانه"],["rate_of_change","نرخ تغییر"],["trend","روند"],["anomaly","ناهنجاری"],["disconnected","قطع ارتباط"],["no_data","بدون داده"]
                  ].map(([v,l]) => <option key={v} value={v}>{l}</option>)}</select></div>
                  <div><label className="text-sm font-medium">منبع</label><select className="w-full border rounded-md p-2 text-sm" value={source} onChange={e => setSource(e.target.value)}>{[
                    ["plc","PLC"],["mqtt","MQTT"],["tag","Tag"],["form","فرم"],["chart","چارت"],["formula","فرمول"],["api","API"],["system","سیستم"],["security","امنیتی"]
                  ].map(([v,l]) => <option key={v} value={v}>{l}</option>)}</select></div>
                </div>
                <div><label className="text-sm font-medium">شناسه منبع</label><Input value={sourceId} onChange={e => setSourceId(e.target.value)} placeholder="شناسه PLC/Tag/..." /></div>
              </CardContent>
            </Card>
            <Card>
              <CardHeader className="flex flex-row items-center justify-between">
                <CardTitle>شرایط (Rule Builder)</CardTitle>
                <div className="flex items-center gap-2">
                  <span className="text-sm text-muted-foreground">عملگر:</span>
                  {["AND","OR"].map(op => <Button key={op} variant={conditions.operator === op ? "default" : "outline"} size="sm" onClick={() => setOperator(op)}>{op}</Button>)}
                </div>
              </CardHeader>
              <CardContent className="space-y-3">
                {conditions.conditions.map((cond: any, idx: number) => (
                  <div key={idx} className="flex items-center gap-2 p-3 border rounded-lg bg-muted/30">
                    <select className="border rounded p-1 text-sm" value={cond.field} onChange={e => updateCondition(idx, "field", e.target.value)}>
                      <option value="">انتخاب فیلد</option>
                      <option value="value">مقدار</option>
                      <option value="rate">نرخ تغییر</option>
                      <option value="trend">روند</option>
                      <option value="quality">کیفیت</option>
                    </select>
                    <select className="border rounded p-1 text-sm" value={cond.operator} onChange={e => updateCondition(idx, "operator", e.target.value)}>
                      <option value=">">بزرگتر از</option>
                      <option value=">=">بزرگتر مساوی</option>
                      <option value="<">کوچکتر از</option>
                      <option value="<=">کوچکتر مساوی</option>
                      <option value="==">مساوی</option>
                      <option value="!=">نامساوی</option>
                      <option value="between">بین</option>
                      <option value="in">در مجموعه</option>
                      <option value="regex">عبارت باقاعده</option>
                    </select>
                    <Input className="w-32" value={cond.value} onChange={e => updateCondition(idx, "value", e.target.value)} placeholder="مقدار" />
                    <Button variant="ghost" size="icon" onClick={() => removeCondition(idx)}><Trash2 className="h-4 w-4 text-red-500" /></Button>
                  </div>
                ))}
                <Button variant="outline" size="sm" onClick={addCondition}><Plus className="h-4 w-4" /> افزودن شرط</Button>
              </CardContent>
            </Card>
            <Card>
              <CardHeader><CardTitle>تنظیمات پیشرفته</CardTitle></CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-3 gap-4">
                  <div><label className="text-sm font-medium">Debounce (ثانیه)</label><Input type="number" defaultValue={0} /></div>
                  <div><label className="text-sm font-medium">Cooldown (ثانیه)</label><Input type="number" defaultValue={60} /></div>
                  <div><label className="text-sm font-medium">رفع خودکار (ثانیه)</label><Input type="number" defaultValue={300} /></div>
                </div>
                <label className="flex items-center gap-2"><input type="checkbox" checked={isActive} onChange={e => setIsActive(e.target.checked)} /> <span className="text-sm">فعال</span></label>
              </CardContent>
            </Card>
          </div>
          <div className="space-y-4">
            <Card>
              <CardHeader><CardTitle>پیش‌نمایش JSON</CardTitle></CardHeader>
              <CardContent><pre className="text-xs bg-muted p-3 rounded-lg overflow-auto max-h-[400px]">{JSON.stringify({ name, code, severity, category, source, conditions, is_active: isActive }, null, 2)}</pre></CardContent>
            </Card>
            <Card>
              <CardHeader><CardTitle>اقدامات</CardTitle></CardHeader>
              <CardContent className="space-y-2">
                <label className="flex items-center gap-2"><input type="checkbox" /> <span className="text-sm">قفل صفحه</span></label>
                <label className="flex items-center gap-2"><input type="checkbox" /> <span className="text-sm">اعلان نقش‌ها</span></label>
                <label className="flex items-center gap-2"><input type="checkbox" /> <span className="text-sm">ایجاد حادثه</span></label>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
'''

ALARM_EVENTS = HEADER + '''import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { alarmEventsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { CheckCircle, XCircle, BellOff, RefreshCw, BarChart3 } from "lucide-react";

export default function AlarmEventsPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading, refetch } = useQuery({ queryKey: ["alarm-events-list", factoryId, search], queryFn: () => alarmEventsAPI.list({ search }).then(r => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];

  const ackMutation = useMutation({ mutationFn: (id: string) => alarmEventsAPI.acknowledge(id), onSuccess: () => refetch() });
  const resolveMutation = useMutation({ mutationFn: (id: string) => alarmEventsAPI.resolve(id), onSuccess: () => refetch() });
  const shelveMutation = useMutation({ mutationFn: (id: string) => alarmEventsAPI.shelve(id, { expires_in_minutes: 60 }), onSuccess: () => refetch() });

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">رویدادهای هشدار</h1>
          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={() => refetch()}><RefreshCw className="h-4 w-4" /> به‌روزرسانی</Button>
            <Button variant="outline" onClick={() => window.location.href = `/factory/${factoryId}/alarms`}><BarChart3 className="h-4 w-4" /> داشبورد</Button>
          </div>
        </div>
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی رویدادها..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/alarms/events/${item.id}`}
          columns={[
            { key: "message", title: "پیام", render: (item: any) => <span className="font-medium">{item.message?.slice(0, 60)}</span> },
            { key: "severity", title: "شدت", render: (item: any) => {
              const colors: any = { disaster: "bg-red-600 text-white", critical: "bg-red-500 text-white", high: "bg-orange-500 text-white", medium: "bg-yellow-500", low: "bg-blue-500", info: "bg-gray-500" };
              return <Badge className={colors[item.severity] || ""}>{item.severity_display}</Badge>;
            }},
            { key: "status", title: "وضعیت", render: (item: any) => {
              const sc: any = { active: "bg-red-100 text-red-700", acknowledged: "bg-blue-100 text-blue-700", resolved: "bg-green-100 text-green-700", shelved: "bg-gray-100 text-gray-700" };
              return <Badge className={sc[item.status] || ""}>{item.status_display}</Badge>;
            }},
            { key: "source_name", title: "منبع" },
            { key: "fired_at", title: "زمان", render: (item: any) => <span className="text-xs">{new Date(item.fired_at).toLocaleString("fa-IR")}</span> },
            { key: "actions", title: "عملیات", render: (item: any) => (
              <div className="flex items-center gap-1" onClick={e => e.stopPropagation()}>
                {item.status === "active" && <Button size="sm" variant="ghost" onClick={() => ackMutation.mutate(item.id)} title="تأیید"><CheckCircle className="h-4 w-4 text-blue-500" /></Button>}
                {["active", "acknowledged"].includes(item.status) && <Button size="sm" variant="ghost" onClick={() => resolveMutation.mutate(item.id)} title="رفع"><XCircle className="h-4 w-4 text-green-500" /></Button>}
                {item.status === "active" && <Button size="sm" variant="ghost" onClick={() => shelveMutation.mutate(item.id)} title="تعویق"><BellOff className="h-4 w-4 text-gray-500" /></Button>}
              </div>
            )},
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

# ──────────────────────────────────────────────
# 2. INCIDENTS
# ──────────────────────────────────────────────
INCIDENT_LIST = HEADER + '''import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { incidentsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Plus, BarChart3, AlertTriangle } from "lucide-react";

export default function IncidentsPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({ queryKey: ["incidents", factoryId, search], queryFn: () => incidentsAPI.list({ search }).then(r => r.data) });
  const { data: dash } = useQuery({ queryKey: ["incident-dash", factoryId], queryFn: () => incidentsAPI.dashboard().then(r => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><AlertTriangle className="h-6 w-6 text-orange-500" /><h1 className="text-2xl font-bold">مدیریت حوادث</h1></div>
          <Button onClick={() => window.location.href = `/factory/${factoryId}/incidents/new`}><Plus className="h-4 w-4" /> حادثه جدید</Button>
        </div>
        {dash && <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">کل</span><p className="text-2xl font-bold">{dash.total}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">باز</span><p className="text-2xl font-bold text-red-500">{dash.open}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">SLA نقض شده</span><p className="text-2xl font-bold text-orange-500">{dash.sla_breached}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">رفع شده امروز</span><p className="text-2xl font-bold text-green-500">{dash.resolved_today}</p></div>
        </div>}
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی حوادث..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/incidents/${item.id}`}
          columns={[
            { key: "title", title: "عنوان", render: (item: any) => <span className="font-medium">{item.title?.slice(0, 60)}</span> },
            { key: "priority", title: "اولویت", render: (item: any) => {
              const pc: any = { critical: "bg-red-500 text-white", high: "bg-orange-500 text-white", medium: "bg-yellow-500", low: "bg-blue-500" };
              return <Badge className={pc[item.priority] || ""}>{item.priority_display}</Badge>;
            }},
            { key: "status", title: "وضعیت", render: (item: any) => {
              const sc: any = { new: "bg-gray-100", assigned: "bg-blue-100 text-blue-700", in_progress: "bg-yellow-100 text-yellow-700", resolved: "bg-green-100 text-green-700", closed: "bg-gray-200" };
              return <Badge className={sc[item.status] || ""}>{item.status_display}</Badge>;
            }},
            { key: "category", title: "دسته", render: (item: any) => <span className="text-sm">{item.category_display}</span> },
            { key: "assigned_to_name", title: "اختصاص یافته به" },
            { key: "sla_breached", title: "SLA", render: (item: any) => item.sla_breached ? <Badge className="bg-red-100 text-red-700">نقض شده</Badge> : <Badge className="bg-green-100 text-green-700">در محدوده</Badge> },
            { key: "created_at", title: "تاریخ", render: (item: any) => <span className="text-xs">{new Date(item.created_at).toLocaleDateString("fa-IR")}</span> },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

INCIDENT_DETAIL = HEADER + '''import { useQuery, useMutation } from "@tanstack/react-query";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { incidentsAPI, incidentTimelineAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { ArrowRight, CheckCircle, Play, XCircle, Lock, Clock, User, FileText, MessageSquare } from "lucide-react";

export default function IncidentDetailPage({ params }: { params: { id: string; incidentId: string } }) {
  const { id: factoryId, incidentId } = params;
  const router = useRouter();
  const [comment, setComment] = useState("");
  const { data: incident, refetch } = useQuery({ queryKey: ["incident", incidentId], queryFn: () => incidentsAPI.detail(incidentId).then(r => r.data) });
  const { data: timelineData } = useQuery({ queryKey: ["incident-timeline", incidentId], queryFn: () => incidentsAPI.timeline(incidentId).then(r => r.data) });
  const tl = Array.isArray(timelineData?.data || timelineData) ? (timelineData?.data || timelineData || []) : [];
  const item = incident?.data || incident;

  const assignMutation = useMutation({ mutationFn: () => incidentsAPI.assign(incidentId, { user_id: "" }), onSuccess: () => refetch() });
  const startMutation = useMutation({ mutationFn: () => incidentsAPI.start(incidentId), onSuccess: () => refetch() });
  const resolveMutation = useMutation({ mutationFn: (d: any) => incidentsAPI.resolve(incidentId, d), onSuccess: () => refetch() });
  const closeMutation = useMutation({ mutationFn: () => incidentsAPI.close(incidentId, { note: comment }), onSuccess: () => { refetch(); router.push(`/factory/${factoryId}/incidents`); } });

  const handleResolve = () => {
    const resolution = prompt("راه حل:");
    if (resolution) resolveMutation.mutate({ resolution });
  };

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center gap-3">
          <Button variant="ghost" size="icon" onClick={() => router.back()}><ArrowRight className="h-5 w-5" /></Button>
          <h1 className="text-2xl font-bold">{item?.title || "جزئیات حادثه"}</h1>
          {item && <Badge className={item.status === "new" ? "bg-gray-100" : item.status === "in_progress" ? "bg-yellow-100 text-yellow-700" : item.status === "resolved" ? "bg-green-100 text-green-700" : "bg-gray-200"}>{item.status_display}</Badge>}
        </div>
        {item && <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-4">
            <Card><CardHeader><CardTitle>توضیحات</CardTitle></CardHeader><CardContent><p>{item.description}</p></CardContent></Card>
            <Card><CardHeader><CardTitle>تایملاین</CardTitle></CardHeader><CardContent>
              {tl.length === 0 ? <p className="text-muted-foreground text-sm">هیچ رویدادی ثبت نشده</p> : (
                <div className="space-y-3">{tl.map((t: any) => (
                  <div key={t.id} className="flex items-start gap-3 p-2 border-b last:border-0">
                    <div className="w-2 h-2 rounded-full bg-primary mt-2" />
                    <div className="flex-1"><p className="text-sm font-medium">{t.action}</p><p className="text-xs text-muted-foreground">{t.description}</p><p className="text-xs text-muted-foreground">{t.user_name} - {new Date(t.created_at).toLocaleString("fa-IR")}</p></div>
                  </div>
                ))}</div>
              )}
            </CardContent></Card>
          </div>
          <div className="space-y-4">
            <Card><CardHeader><CardTitle>عملیات</CardTitle></CardHeader><CardContent className="space-y-2">
              {item.status === "new" && <Button className="w-full" onClick={() => startMutation.mutate()}><Play className="h-4 w-4" /> شروع کار</Button>}
              {["assigned", "in_progress", "waiting"].includes(item.status) && <Button className="w-full" variant="default" onClick={handleResolve}><CheckCircle className="h-4 w-4" /> ثبت راه حل</Button>}
              {item.status === "resolved" && <Button className="w-full" variant="outline" onClick={() => closeMutation.mutate()}><XCircle className="h-4 w-4" /> بستن حادثه</Button>}
            </CardContent></Card>
            <Card><CardHeader><CardTitle>اطلاعات</CardTitle></CardHeader><CardContent className="space-y-2 text-sm">
              <div className="flex justify-between"><span>اولویت:</span><Badge>{item.priority_display}</Badge></div>
              <div className="flex justify-between"><span>دسته:</span><span>{item.category_display}</span></div>
              <div className="flex justify-between"><span>منبع:</span><span>{item.source}</span></div>
              <div className="flex justify-between"><span>اختصاص یافته:</span><span>{item.assigned_to_name || "-"}</span></div>
              <div className="flex justify-between"><span>SLA مهلت:</span><span>{item.sla_deadline ? new Date(item.sla_deadline).toLocaleString("fa-IR") : "-"}</span></div>
              <div className="flex justify-between"><span>هزینه تخمینی:</span><span>{item.estimated_cost ? `${item.estimated_cost} $` : "-"}</span></div>
              <div className="flex justify-between"><span>زمان توقف:</span><span>{item.downtime_minutes ? `${item.downtime_minutes} دقیقه` : "-"}</span></div>
            </CardContent></Card>
          </div>
        </div>}
      </div>
    </AppShell>
  );
}
'''

# ──────────────────────────────────────────────
# 3. WORKFLOWS
# ──────────────────────────────────────────────
WORKFLOW_LIST = HEADER + '''import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { workflowsAPI, workflowInstancesAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Plus, GitBranch, Play, BarChart3 } from "lucide-react";

export default function WorkflowsPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({ queryKey: ["workflows", factoryId, search], queryFn: () => workflowsAPI.list({ search }).then(r => r.data) });
  const { data: dash } = useQuery({ queryKey: ["wf-dash", factoryId], queryFn: () => workflowInstancesAPI.dashboard().then(r => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><GitBranch className="h-6 w-6 text-purple-500" /><h1 className="text-2xl font-bold">گردش کار</h1></div>
          <Button onClick={() => window.location.href = `/factory/${factoryId}/workflows/new`}><Plus className="h-4 w-4" /> گردش کار جدید</Button>
        </div>
        {dash && <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">کل</span><p className="text-xl font-bold">{dash.total}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">فعال</span><p className="text-xl font-bold text-blue-500">{dash.active}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">تکمیل شده</span><p className="text-xl font-bold text-green-500">{dash.completed}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">رد شده</span><p className="text-xl font-bold text-red-500">{dash.rejected}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">وظایف من</span><p className="text-xl font-bold text-purple-500">{dash.my_active}</p></div>
        </div>}
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی گردش کار..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/workflows/${item.id}`}
          columns={[
            { key: "name", title: "نام", render: (item: any) => <span className="font-medium">{item.name}</span> },
            { key: "code", title: "کد" },
            { key: "version", title: "نسخه" },
            { key: "status", title: "وضعیت", render: (item: any) => <Badge className={item.status === "active" ? "bg-green-100 text-green-700" : "bg-gray-100"}>{item.status_display}</Badge> },
            { key: "trigger_type", title: "محرک", render: (item: any) => <span className="text-sm">{item.trigger_type || "-"}</span> },
            { key: "timeout_hours", title: "مهلت (ساعت)" },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

# ──────────────────────────────────────────────
# 4. NOTIFICATIONS
# ──────────────────────────────────────────────
NOTIFICATION_CENTER = HEADER + '''import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { notificationTemplatesAPI, notificationChannelsAPI, notificationDispatchesAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Bell, FileText, Settings, Activity, Mail, Send, Plus } from "lucide-react";

export default function NotificationCenterPage() {
  const { id: factoryId } = useParams();
  const { data: stats } = useQuery({ queryKey: ["notif-stats", factoryId], queryFn: () => notificationDispatchesAPI.stats().then(r => r.data) });
  const { data: templates } = useQuery({ queryKey: ["notif-templates", factoryId], queryFn: () => notificationTemplatesAPI.list().then(r => r.data) });
  const { data: channels } = useQuery({ queryKey: ["notif-channels", factoryId], queryFn: () => notificationChannelsAPI.list().then(r => r.data) });
  const tmpl = Array.isArray(templates?.data || templates) ? (templates?.data || templates || []) : [];
  const chn = Array.isArray(channels?.data || channels) ? (channels?.data || channels || []) : [];
  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Bell className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">مرکز اعلان</h1></div>
          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={() => window.location.href = `/factory/${factoryId}/notifications/templates`}><FileText className="h-4 w-4" /> قالب‌ها</Button>
            <Button variant="outline" onClick={() => window.location.href = `/factory/${factoryId}/notifications/dispatches`}><Send className="h-4 w-4" /> ارسال‌ها</Button>
          </div>
        </div>
        {stats && <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">کل</span><p className="text-xl font-bold">{stats.total}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">در انتظار</span><p className="text-xl font-bold text-yellow-500">{stats.pending}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">ارسال شده</span><p className="text-xl font-bold text-blue-500">{stats.sent}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">تحویل شده</span><p className="text-xl font-bold text-green-500">{stats.delivered}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">ناموفق</span><p className="text-xl font-bold text-red-500">{stats.failed}</p></div>
        </div>}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card><CardHeader><CardTitle>قالب‌های اعلان</CardTitle></CardHeader><CardContent>
            {tmpl.length === 0 ? <p className="text-muted-foreground text-sm">هیچ قالبی یافت نشد</p> : <div className="space-y-2">{tmpl.slice(0, 5).map((t: any) => (
              <div key={t.id} className="flex items-center justify-between p-2 border rounded-lg"><span className="text-sm font-medium">{t.name}</span><Badge variant={t.is_active ? "default" : "secondary"}>{t.is_active ? "فعال" : "غیرفعال"}</Badge></div>
            ))}</div>}
          </CardContent></Card>
          <Card><CardHeader><CardTitle>کانال‌های اعلان</CardTitle></CardHeader><CardContent>
            {chn.length === 0 ? <p className="text-muted-foreground text-sm">هیچ کانالی یافت نشد</p> : <div className="space-y-2">{chn.slice(0, 5).map((c: any) => (
              <div key={c.id} className="flex items-center justify-between p-2 border rounded-lg"><span className="text-sm font-medium">{c.name}</span><Badge variant="outline">{c.channel_type_display}</Badge></div>
            ))}</div>}
          </CardContent></Card>
        </div>
      </div>
    </AppShell>
  );
}
'''

# ──────────────────────────────────────────────
# 5. CAPA
# ──────────────────────────────────────────────
CAPA_LIST = HEADER + '''import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { capaRequestsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Plus, Shield, CheckCircle, XCircle, BarChart3 } from "lucide-react";

export default function CAPAPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({ queryKey: ["capa", factoryId, search], queryFn: () => capaRequestsAPI.list({ search }).then(r => r.data) });
  const { data: dash } = useQuery({ queryKey: ["capa-dash", factoryId], queryFn: () => capaRequestsAPI.dashboard().then(r => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Shield className="h-6 w-6 text-green-600" /><h1 className="text-2xl font-bold">CAPA</h1></div>
          <Button onClick={() => window.location.href = `/factory/${factoryId}/capa/new`}><Plus className="h-4 w-4" /> CAPA جدید</Button>
        </div>
        {dash && <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">کل</span><p className="text-xl font-bold">{dash.total}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">باز</span><p className="text-xl font-bold text-orange-500">{dash.open}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">بسته شده</span><p className="text-xl font-bold text-green-500">{dash.closed}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">موثر</span><p className="text-xl font-bold text-blue-500">{dash.verified_effective}</p></div>
        </div>}
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی CAPA..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/capa/${item.id}`}
          columns={[
            { key: "title", title: "عنوان", render: (item: any) => <span className="font-medium">{item.title?.slice(0, 60)}</span> },
            { key: "capa_type", title: "نوع", render: (item: any) => <Badge className={item.capa_type === "corrective" ? "bg-red-100 text-red-700" : "bg-blue-100 text-blue-700"}>{item.capa_type_display}</Badge> },
            { key: "status", title: "وضعیت", render: (item: any) => {
              const sc: any = { draft: "bg-gray-100", open: "bg-blue-100 text-blue-700", in_progress: "bg-yellow-100 text-yellow-700", review: "bg-purple-100 text-purple-700", approved: "bg-green-100 text-green-700", implemented: "bg-teal-100 text-teal-700", verified: "bg-emerald-100 text-emerald-700", closed: "bg-gray-200" };
              return <Badge className={sc[item.status] || ""}>{item.status_display}</Badge>;
            }},
            { key: "priority", title: "اولویت", render: (item: any) => <Badge className={item.priority === "critical" ? "bg-red-500 text-white" : item.priority === "high" ? "bg-orange-500 text-white" : "bg-yellow-500"}>{item.priority_display}</Badge> },
            { key: "source", title: "منبع" },
            { key: "assigned_to_name", title: "مسئول" },
            { key: "target_date", title: "مهلت", render: (item: any) => item.target_date ? <span className="text-xs">{new Date(item.target_date).toLocaleDateString("fa-IR")}</span> : "-" },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

PAGES = {
    # Alarms
    "alarms/page.tsx": ALARM_DASHBOARD,
    "alarms/rules/page.tsx": ALARM_RULES,
    "alarms/rules/builder/page.tsx": ALARM_RULE_BUILDER,
    "alarms/events/page.tsx": ALARM_EVENTS,
    # Incidents
    "incidents/page.tsx": INCIDENT_LIST,
    "incidents/[incidentId]/page.tsx": INCIDENT_DETAIL,
    # Workflows
    "workflows/page.tsx": WORKFLOW_LIST,
    # Notifications
    "notifications/page.tsx": NOTIFICATION_CENTER,
    # CAPA
    "capa/page.tsx": CAPA_LIST,
}


def main():
    print("FactoryOS Phase 3 — Frontend Generator")
    print("=" * 50)
    for path, content in PAGES.items():
        write_page(path, content)
    print("\n" + "=" * 50)
    print(f"Total: {len(PAGES)} pages generated under frontend/src/app/factory/[id]/")
    print("=" * 50)


if __name__ == "__main__":
    main()
