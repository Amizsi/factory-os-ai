"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { StatusBadge } from "@/components/ui/badge";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { AlertTriangle, CheckCircle, UserCheck } from "lucide-react";

export default function ErrorsPage() {
  const errors = [
    { type: "ValueError", message: "division by zero", count: 42, last_seen: "۱۴:۳۵", status: "unresolved", severity: "critical", assignee: "محمدی" },
    { type: "TypeError", message: "Cannot read property", count: 18, last_seen: "۱۴:۲۰", status: "in_progress", severity: "high", assignee: "احمدی" },
    { type: "Timeout", message: "Connection timeout", count: 7, last_seen: "۱۳:۴۵", status: "resolved", severity: "medium", assignee: "سیستمی" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">مرکز خطاها</h1>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Card><CardHeader><CardTitle>بررسی نشده</CardTitle></CardHeader><CardContent><p className="text-2xl font-bold text-red-600">۱۲</p></CardContent></Card>
          <Card><CardHeader><CardTitle>در حال بررسی</CardTitle></CardHeader><CardContent><p className="text-2xl font-bold text-yellow-600">۴</p></CardContent></Card>
          <Card><CardHeader><CardTitle>رفع شده امروز</CardTitle></CardHeader><CardContent><p className="text-2xl font-bold text-green-600">۳</p></CardContent></Card>
        </div>

        <Card>
          <CardHeader><CardTitle>خطاها</CardTitle></CardHeader>
          <CardContent>
            <DataTable
              data={errors}
              columns={[
                { key: "type", title: "نوع خطا", render: (item) => (
                  <div className="flex items-center gap-2">
                    <AlertTriangle className={`h-4 w-4 ${item.severity === "critical" ? "text-red-500" : "text-yellow-500"}`} />
                    <span className="font-medium">{item.type}</span>
                  </div>
                )},
                { key: "message", title: "پیام" },
                { key: "count", title: "تعداد" },
                { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
                { key: "assignee", title: "ارجاع شده به" },
                { key: "actions", title: "عملیات", render: () => (
                  <div className="flex items-center gap-1">
                    <Button size="sm" variant="ghost"><CheckCircle className="h-4 w-4" /></Button>
                    <Button size="sm" variant="ghost"><UserCheck className="h-4 w-4" /></Button>
                  </div>
                )},
              ]}
            />
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
