"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { employeeAPI } from "@/lib/api";
import { Users, UserPlus, Briefcase, GraduationCap, Search } from "lucide-react";
import { useState } from "react";

const getBadgeVariant = (status: string) => {
  if (status === "active" || status === "employed") return "success" as const;
  if (status === "on_leave") return "warning" as const;
  if (status === "terminated") return "destructive" as const;
  return "default" as const;
};

export default function PersonnelPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: empRes } = useQuery({ queryKey: ["employees", factoryId], queryFn: () => employeeAPI.list().then(r => r.data) });
  const employees = Array.isArray(empRes?.results || empRes) ? (empRes?.results || empRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Users className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">پرسنل</h1></div>
          <Button onClick={() => {}}><UserPlus className="h-4 w-4 ml-1" /> ثبت پرسنل جدید</Button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <MetricsCard title="کل پرسنل" value={employees.length} icon={<Users className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="فعال" value={employees.filter((e: any) => e.status === "active" || e.employment_status === "employed").length} icon={<Briefcase className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="در مرخصی" value={employees.filter((e: any) => e.employment_status === "on_leave").length} icon={<GraduationCap className="h-5 w-5 text-amber-500" />} />
          <MetricsCard title="مهارت‌ها" value="-" icon={<Search className="h-5 w-5 text-purple-500" />} />
        </div>
        <Card>
          <CardHeader><CardTitle>لیست پرسنل</CardTitle></CardHeader>
          <CardContent>
            {employees.length === 0 ? <p className="text-muted-foreground">هیچ پرسنلی یافت نشد</p> : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead><tr className="border-b text-muted-foreground">
                    <th className="text-right p-2">نام</th><th className="text-right p-2">کد پرسنلی</th><th className="text-right p-2">سمت</th><th className="text-right p-2">دپارتمان</th><th className="text-right p-2">وضعیت</th><th className="text-right p-2">عملیات</th>
                  </tr></thead>
                  <tbody>{employees.map((e: any) => (
                    <tr key={e.id} className="border-b hover:bg-muted/50 cursor-pointer" onClick={() => router.push(`/factory/${factoryId}/personnel/${e.id}`)}>
                      <td className="p-2 font-medium">{e.full_name || `${e.first_name || ""} ${e.last_name || ""}`}</td>
                      <td className="p-2">{e.employee_code || e.code || "-"}</td>
                      <td className="p-2">{e.position || e.job_title || "-"}</td>
                      <td className="p-2">{e.department_name || (e.department ? (typeof e.department === "object" ? e.department.name : e.department) : "-")}</td>
                      <td className="p-2"><Badge variant={getBadgeVariant(e.status || e.employment_status)}>{e.status_display || e.status || e.employment_status}</Badge></td>
                      <td className="p-2"><Button variant="ghost" size="sm" onClick={(ev) => { ev.stopPropagation(); router.push(`/factory/${factoryId}/personnel/${e.id}`); }}>جزئیات</Button></td>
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
