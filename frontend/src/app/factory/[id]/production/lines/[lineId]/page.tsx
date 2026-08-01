"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { productionLineAPI, machineGroupAPI, machineAPI } from "@/lib/api";
import { Factory, Cpu, Gauge, ArrowLeft, Plus, Activity, AlertTriangle } from "lucide-react";

export default function ProductionLineDetailPage() {
  const { id: factoryId, lineId } = useParams();
  const router = useRouter();
  const { data: line } = useQuery({ queryKey: ["prod-line", lineId], queryFn: () => productionLineAPI.get(lineId as string).then(r => r.data) });
  const { data: machRes } = useQuery({ queryKey: ["machines-by-line", lineId], queryFn: () => machineAPI.list({ production_line: lineId }).then(r => r.data) });
  const machines = Array.isArray(machRes?.results || machRes) ? (machRes?.results || machRes || []) : [];
  if (!line) return <AppShell><div className="p-6">در حال بارگذاری...</div></AppShell>;

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center gap-3">
          <span className="cursor-pointer" onClick={() => router.back()}><ArrowLeft className="h-5 w-5" /></span>
          <Factory className="h-6 w-6 text-blue-500" />
          <h1 className="text-2xl font-bold">{line.name || line.code}</h1>
          <Badge variant={line.status === "active" ? "success" : "default"}>{line.status_display || line.status}</Badge>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Card className="lg:col-span-2">
            <CardHeader><CardTitle>ماشین‌آلات</CardTitle></CardHeader>
            <CardContent>
              {machines.length === 0 ? <p className="text-muted-foreground">هیچ ماشینی ثبت نشده</p> : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {machines.map((m: any) => (
                    <div key={m.id} className="p-3 border rounded-lg hover:bg-muted/50 cursor-pointer" onClick={() => router.push(`/factory/${factoryId}/production/machines/${m.id}`)}>
                      <div className="flex items-center gap-2">
                        <Cpu className="h-5 w-5 text-amber-500" />
                        <p className="font-medium">{m.name || m.code}</p>
                      </div>
                      <p className="text-xs text-muted-foreground mt-1">{m.machine_type || m.type || ""}</p>
                      <div className="flex items-center gap-2 mt-2">
                        <Badge variant={m.status === "running" ? "success" : m.status === "idle" ? "warning" : m.status === "down" ? "destructive" : "default"}>{m.status_display || m.status || "-"}</Badge>
                        {m.oee && <span className="text-xs">OEE: {m.oee}%</span>}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>اطلاعات خط</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              {line.description && <div><span className="text-xs text-muted-foreground">توضیحات</span><p className="text-sm">{line.description}</p></div>}
              {line.capacity && <div><span className="text-xs text-muted-foreground">ظرفیت</span><p className="text-sm">{line.capacity}</p></div>}
              {line.location && <div><span className="text-xs text-muted-foreground">مکان</span><p className="text-sm">{line.location}</p></div>}
              {line.supervisor && <div><span className="text-xs text-muted-foreground">سرپرست</span><p className="text-sm">{typeof line.supervisor === "object" ? line.supervisor.name : line.supervisor}</p></div>}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
