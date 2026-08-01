"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { DataTable } from "@/components/ui/data-table";
import { AppShell } from "@/components/layout/app-shell";
import { ClipboardCheck } from "lucide-react";

export default function AuditPage() {
  const audits = [
    { user: "رضا محمدی", action: "ورود به سیستم", resource: "/api/auth/login/", ip: "10.0.0.1", date: "۱۴۰۵/۰۵/۰۸ ۱۴:۳۲" },
    { user: "مدیر سیستم", action: "ایجاد کاربر", resource: "/api/users/", ip: "10.0.0.1", date: "۱۴۰۵/۰۵/۰۸ ۱۴:۲۸" },
    { user: "سیستم", action: "بک‌آپ خودکار", resource: "/api/backup/", ip: "-", date: "۱۴۰۵/۰۵/۰۸ ۰۳:۰۰" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">حسابرسی</h1>
        <Card>
          <CardContent>
            <DataTable
              data={audits}
              columns={[
                { key: "user", title: "کاربر" },
                { key: "action", title: "عملیات" },
                { key: "resource", title: "منبع" },
                { key: "ip", title: "IP" },
                { key: "date", title: "تاریخ" },
              ]}
            />
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
