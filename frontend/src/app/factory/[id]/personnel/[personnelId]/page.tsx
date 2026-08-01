"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { employeeAPI } from "@/lib/api";
import { User, Mail, Phone, MapPin, Calendar, Briefcase, ArrowRight } from "lucide-react";

export default function PersonnelDetailPage() {
  const { id: factoryId, personnelId } = useParams();
  const router = useRouter();
  const { data: emp } = useQuery({ queryKey: ["employee", personnelId], queryFn: () => employeeAPI.get(personnelId as string).then(r => r.data) });
  if (!emp) return <AppShell><div className="p-6">در حال بارگذاری...</div></AppShell>;

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center gap-3">
          <Button variant="ghost" onClick={() => router.back()}><ArrowRight className="h-4 w-4 ml-1" /> بازگشت</Button>
          <User className="h-6 w-6 text-blue-500" />
          <h1 className="text-2xl font-bold">{emp.full_name || `${emp.first_name || ""} ${emp.last_name || ""}`}</h1>
          <Badge variant={emp.status === "active" ? "success" : emp.status === "on_leave" ? "warning" : "default"}>{emp.status_display || emp.status}</Badge>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Card className="lg:col-span-2">
            <CardHeader><CardTitle>اطلاعات فردی</CardTitle></CardHeader>
            <CardContent className="grid grid-cols-2 gap-4">
              <InfoRow icon={<Mail className="h-4 w-4" />} label="ایمیل" value={emp.email || "-"} />
              <InfoRow icon={<Phone className="h-4 w-4" />} label="تلفن" value={emp.phone || emp.mobile || "-"} />
              <InfoRow icon={<MapPin className="h-4 w-4" />} label="آدرس" value={emp.address || "-"} />
              <InfoRow icon={<Calendar className="h-4 w-4" />} label="تاریخ استخدام" value={emp.hire_date || emp.join_date || "-"} />
              <InfoRow icon={<Briefcase className="h-4 w-4" />} label="سمت" value={emp.position || emp.job_title || "-"} />
              <InfoRow icon={<Calendar className="h-4 w-4" />} label="کد پرسنلی" value={emp.employee_code || emp.code || "-"} />
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>سایر اطلاعات</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              {emp.department && <div><span className="text-xs text-muted-foreground">دپارتمان</span><p className="font-medium">{typeof emp.department === "object" ? emp.department.name : emp.department}</p></div>}
              {emp.section && <div><span className="text-xs text-muted-foreground">بخش</span><p className="font-medium">{typeof emp.section === "object" ? emp.section.name : emp.section}</p></div>}
              {emp.supervisor && <div><span className="text-xs text-muted-foreground">سرپرست</span><p className="font-medium">{typeof emp.supervisor === "object" ? emp.supervisor.full_name || emp.supervisor.name : emp.supervisor}</p></div>}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}

function InfoRow({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return <div className="flex items-start gap-2"><div className="mt-0.5 text-muted-foreground">{icon}</div><div><p className="text-xs text-muted-foreground">{label}</p><p className="font-medium">{value}</p></div></div>;
}
