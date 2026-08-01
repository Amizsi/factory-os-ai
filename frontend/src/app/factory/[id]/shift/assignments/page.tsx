"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { shiftAssignmentAPI, shiftTypeAPI } from "@/lib/api";
import { Users, ArrowLeft, Plus, Calendar } from "lucide-react";

export default function ShiftAssignmentsPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: assignRes } = useQuery({ queryKey: ["shift-assign", factoryId], queryFn: () => shiftAssignmentAPI.list().then(r => r.data) });
  const assignments = Array.isArray(assignRes?.results || assignRes) ? (assignRes?.results || assignRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="cursor-pointer" onClick={() => router.back()}><ArrowLeft className="h-5 w-5" /></span>
            <Users className="h-6 w-6 text-blue-500" />
            <h1 className="text-2xl font-bold">تخصیص شیفت</h1>
          </div>
          <Button><Plus className="h-4 w-4 ml-1" /> تخصیص جدید</Button>
        </div>
        <Card>
          <CardHeader><CardTitle>لیست تخصیص‌ها</CardTitle></CardHeader>
          <CardContent>
            {assignments.length === 0 ? <p className="text-muted-foreground">هیچ تخصیصی یافت نشد</p> : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead><tr className="border-b text-muted-foreground">
                    <th className="text-right p-2">پرسنل</th><th className="text-right p-2">نوع شیفت</th><th className="text-right p-2">تاریخ</th><th className="text-right p-2">وضعیت</th>
                  </tr></thead>
                  <tbody>{assignments.map((a: any) => (
                    <tr key={a.id} className="border-b hover:bg-muted/50">
                      <td className="p-2 font-medium">{a.employee_name || a.employee?.full_name || a.employee || "-"}</td>
                      <td className="p-2">{a.shift_type_name || a.shift_type?.name || "-"}</td>
                      <td className="p-2">{a.date ? new Date(a.date).toLocaleDateString("fa-IR") : "-"}</td>
                      <td className="p-2"><Badge variant={a.is_active !== false ? "success" : "default"}>{a.is_active !== false ? "فعال" : "غیرفعال"}</Badge></td>
                    </tr>
                  ))}</tbody>
                </table>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
