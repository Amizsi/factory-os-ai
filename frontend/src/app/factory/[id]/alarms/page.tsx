"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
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
