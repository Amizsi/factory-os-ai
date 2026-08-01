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
