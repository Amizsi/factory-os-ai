"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { DataTable } from "@/components/ui/data-table";
import { AppShell } from "@/components/layout/app-shell";
import { Clock, Plus, Play, Pause } from "lucide-react";

export default function SchedulerPage() {
  const tasks = [
    { name: "بک‌آپ روزانه", cron: "0 3 * * *", last: "امروز ۰۳:۰۰", status: "active", next: "فردا ۰۳:۰۰" },
    { name: "پاک‌سازی لاگ", cron: "0 0 * * 0", last: "۲ روز پیش", status: "active", next: "۴ روز دیگر" },
    { name: "گزارش هفتگی", cron: "0 8 * * 1", last: "۶ روز پیش", status: "failed", next: "۱ روز دیگر" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">زمانبندی</h1>
          <Button><Plus className="h-4 w-4" /> وظیفه جدید</Button>
        </div>

        <Card>
          <CardHeader><CardTitle>وظایف زمانبندی شده</CardTitle></CardHeader>
          <CardContent>
            <DataTable
              data={tasks}
              columns={[
                { key: "name", title: "نام" },
                { key: "cron", title: "کرون", render: (item) => <code className="text-xs bg-muted px-2 py-1 rounded">{item.cron}</code> },
                { key: "last", title: "آخرین اجرا" },
                { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
                { key: "next", title: "اجرای بعدی" },
                { key: "actions", title: "عملیات", render: () => (
                  <div className="flex items-center gap-1">
                    <Button size="sm" variant="ghost"><Pause className="h-4 w-4" /></Button>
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
