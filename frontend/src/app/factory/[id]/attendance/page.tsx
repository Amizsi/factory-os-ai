"use client";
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
            <Button className="bg-green-600 hover:bg-green-700" onClick={() => clockInMut.mutate({})}>
              <LogIn className="h-4 w-4 ml-1" /> ورود
            </Button>
            <Button className="bg-red-600 hover:bg-red-700" onClick={() => clockOutMut.mutate({})}>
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
