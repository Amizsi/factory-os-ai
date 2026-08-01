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
