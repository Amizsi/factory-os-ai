"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { machineAPI } from "@/lib/api";
import { Cpu, ArrowLeft, Activity, Gauge, TrendingUp } from "lucide-react";

export default function MachineDetailPage() {
  const { id: factoryId, machineId } = useParams();
  const router = useRouter();
  const { data: m } = useQuery({ queryKey: ["machine", machineId], queryFn: () => machineAPI.get(machineId as string).then(r => r.data) });
  const { data: tel } = useQuery({ queryKey: ["machine-telemetry", machineId], queryFn: () => machineAPI.telemetry(machineId as string).then(r => r.data) });
  if (!m) return <AppShell><div className="p-6">در حال بارگذاری...</div></AppShell>;
  const telemetry = Array.isArray(tel?.results || tel) ? (tel?.results || tel || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center gap-3">
          <span className="cursor-pointer" onClick={() => router.back()}><ArrowLeft className="h-5 w-5" /></span>
          <Cpu className="h-6 w-6 text-amber-500" />
          <h1 className="text-2xl font-bold">{m.name || m.code}</h1>
          <Badge variant={m.status === "running" ? "success" : m.status === "idle" ? "warning" : m.status === "down" ? "destructive" : "default"}>{m.status_display || m.status}</Badge>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Card><CardContent className="pt-4 text-center"><Gauge className="h-6 w-6 mx-auto text-blue-500" /><p className="text-2xl font-bold mt-2">{m.oee ?? "-"}%</p><p className="text-xs text-muted-foreground">OEE</p></CardContent></Card>
          <Card><CardContent className="pt-4 text-center"><Activity className="h-6 w-6 mx-auto text-green-500" /><p className="text-2xl font-bold mt-2">{m.availability ?? "-"}%</p><p className="text-xs text-muted-foreground">Availability</p></CardContent></Card>
          <Card><CardContent className="pt-4 text-center"><TrendingUp className="h-6 w-6 mx-auto text-purple-500" /><p className="text-2xl font-bold mt-2">{m.performance ?? "-"}%</p><p className="text-xs text-muted-foreground">Performance</p></CardContent></Card>
          <Card><CardContent className="pt-4 text-center"><Activity className="h-6 w-6 mx-auto text-amber-500" /><p className="text-2xl font-bold mt-2">{m.quality ?? "-"}%</p><p className="text-xs text-muted-foreground">Quality</p></CardContent></Card>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle>مشخصات</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              <SpecRow label="نوع" value={m.machine_type || m.type || "-"} />
              <SpecRow label="مدل" value={m.model || "-"} />
              <SpecRow label="شماره سریال" value={m.serial_number || m.serial || "-"} />
              <SpecRow label="خط تولید" value={m.production_line_name || (typeof m.production_line === "object" ? m.production_line?.name : m.production_line) || "-"} />
              <SpecRow label="تاریخ نصب" value={m.install_date ? new Date(m.install_date).toLocaleDateString("fa-IR") : "-"} />
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>تله‌متری</CardTitle></CardHeader>
            <CardContent>
              {telemetry.length === 0 ? <p className="text-muted-foreground">داده‌ای موجود نیست</p> : (
                <div className="space-y-2">{telemetry.slice(0, 15).map((t: any) => (
                  <div key={t.id} className="flex items-center justify-between p-2 border-b last:border-0">
                    <span className="text-sm font-medium">{t.metric || t.name || t.key || "-"}</span>
                    <div className="flex items-center gap-2">
                      <span className="text-sm">{t.value ?? "-"}</span>
                      <span className="text-xs text-muted-foreground">{t.unit || ""}</span>
                      <span className="text-xs text-muted-foreground">{t.timestamp ? new Date(t.timestamp).toLocaleTimeString("fa-IR") : ""}</span>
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

function SpecRow({ label, value }: { label: string; value: string }) {
  return <div className="flex justify-between border-b pb-1"><span className="text-xs text-muted-foreground">{label}</span><span className="text-sm font-medium">{value}</span></div>;
}
