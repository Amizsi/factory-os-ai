"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { shiftTypeAPI, shiftAssignmentAPI, shiftSwapAPI } from "@/lib/api";
import { Clock, Calendar, Users, RefreshCw, Plus, ArrowLeft } from "lucide-react";
import { useState } from "react";

export default function ShiftPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: typesRes } = useQuery({ queryKey: ["shift-types", factoryId], queryFn: () => shiftTypeAPI.list().then(r => r.data) });
  const { data: assignRes } = useQuery({ queryKey: ["shift-assign", factoryId], queryFn: () => shiftAssignmentAPI.list().then(r => r.data) });
  const types = Array.isArray(typesRes?.results || typesRes) ? (typesRes?.results || typesRes || []) : [];
  const assignments = Array.isArray(assignRes?.results || assignRes) ? (assignRes?.results || assignRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Calendar className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">مدیریت شیفت</h1></div>
          <div className="flex gap-2">
            <Button variant="outline" onClick={() => router.push(`/factory/${factoryId}/shift/assignments`)}><Users className="h-4 w-4 ml-1" /> تخصیص‌ها</Button>
            <Button><Plus className="h-4 w-4 ml-1" /> شیفت جدید</Button>
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <MetricsCard title="نوع شیفت" value={types.length} icon={<Clock className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="تخصیص‌ها" value={assignments.length} icon={<Users className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="درخواست تعویض" value="-" icon={<RefreshCw className="h-5 w-5 text-amber-500" />} />
          <MetricsCard title="استثناها" value="-" icon={<Calendar className="h-5 w-5 text-red-500" />} />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle>انواع شیفت</CardTitle></CardHeader>
            <CardContent>
              {types.length === 0 ? <p className="text-muted-foreground">هیچ نوع شیفتی تعریف نشده</p> : (
                <div className="space-y-2">{types.map((t: any) => (
                  <div key={t.id} className="flex items-center justify-between p-3 border rounded-lg">
                    <div><p className="font-medium">{t.name}</p><p className="text-xs text-muted-foreground">{t.start_time} - {t.end_time}</p></div>
                    <Badge variant={t.is_active ? "success" : "default"}>{t.is_active ? "فعال" : "غیرفعال"}</Badge>
                  </div>
                ))}</div>
              )}
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>تخصیص‌های امروز</CardTitle></CardHeader>
            <CardContent>
              {assignments.length === 0 ? <p className="text-muted-foreground">هیچ تخصیصی یافت نشد</p> : (
                <div className="space-y-2">{assignments.slice(0, 10).map((a: any) => (
                  <div key={a.id} className="flex items-center justify-between p-2 border-b last:border-0">
                    <div><p className="text-sm font-medium">{a.employee_name || a.employee?.full_name || a.employee || "-"}</p><p className="text-xs text-muted-foreground">{a.shift_type_name || a.shift_type?.name || "-"}</p></div>
                    <span className="text-xs text-muted-foreground">{a.date || ""}</span>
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
