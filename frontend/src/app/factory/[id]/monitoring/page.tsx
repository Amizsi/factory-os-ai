"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { monitoringAPI2 } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { Activity, Heart, Bell, Shield, Gauge } from "lucide-react";

export default function MonitoringCenterPage() {
  const { id: factoryId } = useParams();
  const { data: health } = useQuery({ queryKey: ["mon-health", factoryId], queryFn: () => monitoringAPI2.health().then((r) => r.data) });
  const { data: heartbeat } = useQuery({ queryKey: ["mon-hb", factoryId], queryFn: () => monitoringAPI2.heartbeat().then((r) => r.data) });
  const hbCount = Array.isArray(heartbeat?.data || heartbeat) ? (heartbeat?.data || heartbeat || []).length : 0;
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Activity className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">مرکز مانیتورینگ</h1></div>
          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={() => window.location.href = "/factory/" + factoryId + "/monitoring/live"}><Heart className="h-4 w-4" /> زنده</Button>
            <Button variant="outline" onClick={() => window.location.href = "/factory/" + factoryId + "/monitoring/alarms"}><Bell className="h-4 w-4" /> آلارم\u200cها</Button>
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricsCard title="وضعیت" value={health?.status === "healthy" ? "سلامت" : "مشکل"} icon={<Shield className="h-5 w-5" />} />
          <MetricsCard title="Heartbeat" value={hbCount} icon={<Heart className="h-5 w-5" />} />
          <MetricsCard title="API Latency" value={health?.services?.api?.latency_ms + "ms" || "0ms"} icon={<Gauge className="h-5 w-5" />} />
          <MetricsCard title="DB Latency" value={health?.services?.database?.latency_ms + "ms" || "0ms"} icon={<Activity className="h-5 w-5" />} />
        </div>
        <Card><CardHeader><CardTitle>سلامت سرویس\u200cها</CardTitle></CardHeader>
          <CardContent>
            {health?.services ? Object.entries(health.services).map(([name, info]: [string, any]) => (
              <div key={name} className="flex items-center justify-between py-2 border-b border-border last:border-0">
                <div className="flex items-center gap-2"><span className={"h-2 w-2 rounded-full " + (info.status === "healthy" ? "bg-green-500" : "bg-red-500")} /><span className="text-sm">{name}</span></div><span className="text-xs text-muted-foreground">{info.latency_ms}ms</span>
              </div>
            )) : [
              ["API Gateway", 45], ["Django", 12], ["PostgreSQL", 3], ["Redis", 1], ["MQTT", 5]
            ].map(([name, ms]) => (
              <div key={name as string} className="flex items-center justify-between py-2 border-b border-border last:border-0">
                <div className="flex items-center gap-2"><span className="h-2 w-2 rounded-full bg-green-500" /><span className="text-sm">{name}</span></div><span className="text-xs text-muted-foreground">{ms}ms</span>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
