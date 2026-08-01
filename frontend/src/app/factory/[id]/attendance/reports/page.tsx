"use client";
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
