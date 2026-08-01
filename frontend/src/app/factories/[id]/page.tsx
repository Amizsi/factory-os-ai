"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { tenantsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Factory, Users, Calendar, Globe, HardDrive, Activity } from "lucide-react";

export default function FactoryDetailPage() {
  const { id } = useParams();
  const { data: factory, isLoading } = useQuery({
    queryKey: ["tenant", id],
    queryFn: () => tenantsAPI.detail(id as string).then((r) => r.data),
  });

  if (isLoading) {
    return (
      <AppShell>
        <div className="space-y-6">
          <div className="skeleton h-8 w-48" />
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {Array.from({ length: 3 }).map((_, i) => <div key={i} className="skeleton h-48 rounded-xl" />)}
          </div>
        </div>
      </AppShell>
    );
  }

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Factory className="h-8 w-8 text-primary" />
            <div>
              <h1 className="text-2xl font-bold">{factory?.name}</h1>
              <p className="text-sm text-muted-foreground">{factory?.code} • {factory?.industry_type}</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <StatusBadge status={factory?.status} />
            <Button variant="outline">ویرایش</Button>
            <Button variant="danger">تعلیق</Button>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Card>
            <CardHeader><CardTitle>اطلاعات</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">دامنه</span><span className="text-sm">{factory?.domain || "-"}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">شناسه</span><span className="text-sm">{factory?.slug}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">تاریخ ایجاد</span><span className="text-sm">{factory?.created_at ? new Date(factory.created_at).toLocaleDateString("fa-IR") : "-"}</span></div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle>ماژول‌ها</CardTitle></CardHeader>
            <CardContent>
              <div className="space-y-2">
                {[
                  { name: "داشبورد", active: true },
                  { name: "کاربران", active: true },
                  { name: "گزارشات", active: true },
                  { name: "هوش مصنوعی", active: false },
                  { name: "PLC", active: false },
                ].map((mod) => (
                  <div key={mod.name} className="flex items-center justify-between py-1">
                    <span className="text-sm">{mod.name}</span>
                    <span className={`h-2 w-2 rounded-full ${mod.active ? "bg-green-500" : "bg-gray-300"}`} />
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle>لایسنس</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              <p className="text-sm">پلن: طلایی</p>
              <p className="text-sm">انقضا: ۱۴۰۶/۰۱/۰۱</p>
              <p className="text-sm">وضعیت: <StatusBadge status="active" /></p>
              <Button variant="outline" size="sm">تمدید</Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
