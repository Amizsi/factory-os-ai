"""
FactoryOS Phase 2 Frontend Generator — Part 1: Header + PLC pages
"""
import os

OUTPUT = os.path.join("frontend", "src")
def w(path, content):
    full = os.path.join(OUTPUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content.lstrip("\n"))
    print(f"  [OK] {path}")

PLC_LIST = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { plcsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Plus, Cpu, Wifi, WifiOff } from "lucide-react";

export default function PlcListPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["plcs", factoryId, search],
    queryFn: () => plcsAPI.list({ tenant: factoryId, search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">مدیریت PLC\u200cها</h1>
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی PLC..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/plcs/${item.id}`}
          actions={<Button onClick={() => window.location.href = `/factory/${factoryId}/plcs/new`}><Plus className="h-4 w-4" /> PLC جدید</Button>}
          columns={[
            { key: "name", title: "نام", render: (item) => (
              <div className="flex items-center gap-2">
                <Cpu className="h-4 w-4 text-muted-foreground" />
                <span className="font-medium">{item.name}</span>
              </div>
            )},
            { key: "protocol", title: "پروتکل" },
            { key: "ip_address", title: "آدرس" },
            { key: "status", title: "وضعیت", render: (item) => (
              <span className="inline-flex items-center gap-1">
                {item.is_online ? <Wifi className="h-3 w-3 text-green-500" /> : <WifiOff className="h-3 w-3 text-red-500" />}
                <StatusBadge status={item.is_online ? "active" : "inactive"} />
              </span>
            )},
            { key: "tag_count", title: "Tag\u200cها" },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

PLC_DETAIL = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { plcsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Cpu, Wifi, WifiOff, Activity, List, Bell } from "lucide-react";

export default function PlcDetailPage() {
  const { id: factoryId, plcId } = useParams();
  const { data: plc, isLoading } = useQuery({
    queryKey: ["plc", plcId],
    queryFn: () => plcsAPI.detail(plcId as string).then((r) => r.data),
  });
  if (isLoading) return (
    <AppShell><div className="space-y-6">
      <div className="skeleton h-8 w-48" />
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {Array.from({ length: 3 }).map((_, i) => <div key={i} className="skeleton h-48 rounded-xl" />)}
      </div>
    </div></AppShell>
  );
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Cpu className="h-8 w-8 text-primary" />
            <div>
              <h1 className="text-2xl font-bold">{plc?.name}</h1>
              <p className="text-sm text-muted-foreground">{plc?.protocol} \u2022 {plc?.ip_address}:{plc?.port}</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {plc?.is_online ? <Wifi className="h-4 w-4 text-green-500" /> : <WifiOff className="h-4 w-4 text-red-500" />}
            <StatusBadge status={plc?.is_online ? "active" : "inactive"} />
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button variant="outline" onClick={() => window.location.href = `/factory/${factoryId}/plcs/${plcId}/tags`}>
            <List className="h-4 w-4" /> Tag\u200cها
          </Button>
          <Button variant="outline" onClick={() => window.location.href = `/factory/${factoryId}/plcs/${plcId}/alarms`}>
            <Bell className="h-4 w-4" /> آلارم\u200cها
          </Button>
          <Button variant="outline" onClick={() => window.location.href = `/factory/${factoryId}/plcs/${plcId}/monitoring`}>
            <Activity className="h-4 w-4" /> مانیتورینگ
          </Button>
          <Button variant="outline" onClick={() => plcsAPI.test(plcId as string)}>تست اتصال</Button>
          <Button variant="outline" onClick={() => plcsAPI.scan(plcId as string)}>اسکن خودکار</Button>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Card>
            <CardHeader><CardTitle>اطلاعات PLC</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">پروتکل</span><span className="text-sm">{plc?.protocol}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">آدرس IP</span><span className="text-sm">{plc?.ip_address}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">پورت</span><span className="text-sm">{plc?.port}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">Slot / Rack</span><span className="text-sm">{plc?.slot ?? "-"} / {plc?.rack ?? "-"}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">تعداد Tag</span><span className="text-sm">{plc?.tag_count || 0}</span></div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>اتصال</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">وضعیت</span><StatusBadge status={plc?.is_online ? "active" : "inactive"} /></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">آخرین اتصال</span><span className="text-sm">{plc?.last_connected_at ? new Date(plc.last_connected_at).toLocaleDateString("fa-IR") : "-"}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">Poll Interval</span><span className="text-sm">{plc?.poll_interval ?? 1}s</span></div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>عملیات</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              <Button className="w-full" variant="outline" onClick={() => plcsAPI.discover(plcId as string)}>کشف خودکار</Button>
              <Button className="w-full" variant="outline" onClick={() => plcsAPI.scan(plcId as string)}>اسکن Tag\u200cها</Button>
              <Button className="w-full" variant="outline" onClick={() => plcsAPI.test(plcId as string)}>تست اتصال</Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
'''

PLC_NEW = r'''
"use client";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { plcsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { Cpu, ArrowLeft } from "lucide-react";

export default function NewPlcPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const [form, setForm] = useState({ name: "", protocol: "opcua", ip_address: "", port: 4840, slot: 0, rack: 0, poll_interval: 1, description: "" });
  const [loading, setLoading] = useState(false);
  const protocols = [
    { value: "opcua", label: "OPC UA" },
    { value: "s7", label: "Siemens S7" },
    { value: "modbus", label: "Modbus TCP" },
    { value: "modbus_rtu", label: "Modbus RTU" },
    { value: "fins", label: "Omron FINS" },
    { value: "melsec", label: "Mitsubishi MELSEC" },
  ];
  const handleSubmit = async () => {
    setLoading(true);
    try {
      const { data } = await plcsAPI.create({ ...form, tenant: factoryId });
      router.push(`/factory/${factoryId}/plcs/${data.id}`);
    } catch (e) { alert("خطا در ایجاد PLC"); } finally { setLoading(false); }
  };
  return (
    <AppShell>
      <div className="max-w-2xl mx-auto space-y-6">
        <div className="flex items-center gap-3">
          <Button variant="ghost" onClick={() => router.back()}><ArrowLeft className="h-4 w-4" /></Button>
          <Cpu className="h-6 w-6 text-primary" />
          <h1 className="text-2xl font-bold">PLC جدید</h1>
        </div>
        <Card>
          <CardHeader><CardTitle>مشخصات PLC</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-1">
                <label className="text-sm font-medium">نام</label>
                <Input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="PLC خط تولید ۱" />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">پروتکل</label>
                <select className="h-10 w-full rounded-lg border border-border bg-background px-3 text-sm" value={form.protocol} onChange={(e) => setForm({ ...form, protocol: e.target.value })}>
                  {protocols.map((p) => <option key={p.value} value={p.value}>{p.label}</option>)}
                </select>
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">آدرس IP</label>
                <Input value={form.ip_address} onChange={(e) => setForm({ ...form, ip_address: e.target.value })} placeholder="192.168.1.10" />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">پورت</label>
                <Input type="number" value={form.port} onChange={(e) => setForm({ ...form, port: parseInt(e.target.value) })} />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">Slot</label>
                <Input type="number" value={form.slot} onChange={(e) => setForm({ ...form, slot: parseInt(e.target.value) })} />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">Rack</label>
                <Input type="number" value={form.rack} onChange={(e) => setForm({ ...form, rack: parseInt(e.target.value) })} />
              </div>
              <div className="col-span-2 space-y-1">
                <label className="text-sm font-medium">توضیحات</label>
                <textarea className="h-20 w-full rounded-lg border border-border bg-background px-3 py-2 text-sm" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} placeholder="توضیحات..." />
              </div>
            </div>
            <Button className="w-full" onClick={handleSubmit} disabled={loading}>{loading ? "در حال ایجاد..." : "ایجاد PLC"}</Button>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
'''

PLC_TAGS = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { plcsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, Hash } from "lucide-react";

export default function PlcTagsPage() {
  const { id: factoryId, plcId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["plc-tags", plcId, search],
    queryFn: () => plcsAPI.tags(plcId as string, { search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <Button variant="ghost" onClick={() => window.history.back()}><ArrowLeft className="h-4 w-4" /></Button>
          <h1 className="text-2xl font-bold">Tag\u200cهای PLC</h1>
        </div>
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی Tag..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/tags/${item.id}`}
          columns={[
            { key: "name", title: "نام", render: (item) => (
              <div className="flex items-center gap-2"><Hash className="h-4 w-4 text-muted-foreground" /><span className="font-medium">{item.name}</span></div>
            )},
            { key: "address", title: "آدرس" },
            { key: "data_type", title: "نوع داده" },
            { key: "unit", title: "واحد" },
            { key: "value", title: "مقدار فعلی" },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

PLC_ALARMS = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { alarmsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, Bell, CheckCircle } from "lucide-react";

export default function PlcAlarmsPage() {
  const { id: factoryId, plcId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading, refetch } = useQuery({
    queryKey: ["alarms", plcId, search],
    queryFn: () => alarmsAPI.list({ plc: plcId, search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  const handleAcknowledge = async (id: string) => { await alarmsAPI.acknowledge(id); refetch(); };
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <Button variant="ghost" onClick={() => window.history.back()}><ArrowLeft className="h-4 w-4" /></Button>
          <Bell className="h-6 w-6 text-primary" />
          <h1 className="text-2xl font-bold">آلارم\u200cها</h1>
        </div>
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی آلارم..."
          onSearch={setSearch}
          columns={[
            { key: "name", title: "نام", render: (item) => <span className="font-medium">{item.name}</span> },
            { key: "severity", title: "شدت", render: (item) => (
              <StatusBadge status={item.severity === "critical" ? "suspended" : item.severity === "warning" ? "pending" : "active"} />
            )},
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "triggered_at", title: "زمان", render: (item) => item.triggered_at ? new Date(item.triggered_at).toLocaleDateString("fa-IR") : "-" },
            { key: "actions", title: "عملیات", render: (item) => item.status === "open" ? (
              <Button size="sm" variant="outline" onClick={(e) => { e.stopPropagation(); handleAcknowledge(item.id); }}>
                <CheckCircle className="h-3 w-3" /> تایید
              </Button>
            ) : null },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

PLC_MONITORING = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { plcsAPI, monitoringAPI2 } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, Cpu, Wifi, Clock, Activity, Database } from "lucide-react";

export default function PlcMonitoringPage() {
  const { plcId } = useParams();
  const { data: plc } = useQuery({ queryKey: ["plc", plcId], queryFn: () => plcsAPI.detail(plcId as string).then((r) => r.data) });
  const { data: perf } = useQuery({ queryKey: ["monitoring-perf", plcId], queryFn: () => monitoringAPI2.performance().then((r) => r.data) });
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => window.history.back()} className="rounded-lg p-1.5 hover:bg-muted"><ArrowLeft className="h-4 w-4" /></button>
          <Activity className="h-6 w-6 text-primary" />
          <h1 className="text-2xl font-bold">مانیتورینگ {plc?.name || "PLC"}</h1>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricsCard title="وضعیت اتصال" value={plc?.is_online ? "آنلاین" : "آفلاین"} icon={<Wifi className="h-5 w-5" />} />
          <MetricsCard title="Poll Interval" value={`${plc?.poll_interval ?? 1}s`} icon={<Clock className="h-5 w-5" />} />
          <MetricsCard title="تعداد Tag" value={plc?.tag_count || 0} icon={<Database className="h-5 w-5" />} />
          <MetricsCard title="تأخیر" value={`${perf?.avg_latency_ms || 0}ms`} icon={<Activity className="h-5 w-5" />} />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle>اتصال لحظه\u200cای</CardTitle></CardHeader>
            <CardContent className="flex items-center justify-center h-48 text-muted-foreground">
              <div className="text-center">
                <Cpu className="h-12 w-12 mx-auto mb-2 opacity-50" />
                <p>نمودار اتصال لحظه\u200cای</p>
                <p className="text-xs">(پس از اتصال WebSocket فعال می\u200cشود)</p>
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>مقادیر Tag</CardTitle></CardHeader>
            <CardContent className="flex items-center justify-center h-48 text-muted-foreground">
              <div className="text-center">
                <Activity className="h-12 w-12 mx-auto mb-2 opacity-50" />
                <p>نمودار مقادیر Tag</p>
                <p className="text-xs">(پس از اتصال WebSocket فعال می\u200cشود)</p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
'''

TAG_BROWSER = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { tagsAPI, tagGroupsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { AppShell } from "@/components/layout/app-shell";
import { Hash } from "lucide-react";

export default function TagBrowserPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const [groupFilter, setGroupFilter] = useState("");
  const { data: tags, isLoading } = useQuery({
    queryKey: ["tags", factoryId, search, groupFilter],
    queryFn: () => tagsAPI.list({ tenant: factoryId, search, group: groupFilter || undefined }).then((r) => r.data),
  });
  const { data: groups } = useQuery({
    queryKey: ["tag-groups", factoryId],
    queryFn: () => tagGroupsAPI.list({ tenant: factoryId }).then((r) => r.data),
  });
  const items = Array.isArray(tags?.data || tags) ? (tags?.data || tags || []) : [];
  const groupList = Array.isArray(groups?.data || groups) ? (groups?.data || groups || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">مرورگر Tag</h1>
          <div className="flex items-center gap-2">
            <select className="h-10 rounded-lg border border-border bg-background px-3 text-sm" value={groupFilter} onChange={(e) => setGroupFilter(e.target.value)}>
              <option value="">همه گروه\u200cها</option>
              {groupList.map((g: any) => <option key={g.id} value={g.id}>{g.name}</option>)}
            </select>
          </div>
        </div>
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی Tag..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/tags/${item.id}`}
          columns={[
            { key: "name", title: "نام", render: (item) => <div className="flex items-center gap-2"><Hash className="h-4 w-4 text-muted-foreground" /><span className="font-medium">{item.name}</span></div> },
            { key: "address", title: "آدرس" },
            { key: "data_type", title: "نوع داده" },
            { key: "value", title: "مقدار", render: (item) => <span className="font-mono">{item.value ?? "-"}</span> },
            { key: "unit", title: "واحد" },
            { key: "quality", title: "کیفیت", render: (item) => item.quality === "good" ? <span className="text-green-600">خوب</span> : <span className="text-red-600">ضعیف</span> },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

# Execute generation
pages = [
    ("factory/[id]/plcs/page.tsx", PLC_LIST),
    ("factory/[id]/plcs/[plcId]/page.tsx", PLC_DETAIL),
    ("factory/[id]/plcs/new/page.tsx", PLC_NEW),
    ("factory/[id]/plcs/[plcId]/tags/page.tsx", PLC_TAGS),
    ("factory/[id]/plcs/[plcId]/alarms/page.tsx", PLC_ALARMS),
    ("factory/[id]/plcs/[plcId]/monitoring/page.tsx", PLC_MONITORING),
    ("factory/[id]/tags/page.tsx", TAG_BROWSER),
]

n = 0
for path, content in pages:
    w(path, content)
    n += 1
print(f"\n=== Part 1 done: {n} pages ===")
