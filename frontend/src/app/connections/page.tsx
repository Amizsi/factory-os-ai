"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { DataTable } from "@/components/ui/data-table";
import { AppShell } from "@/components/layout/app-shell";
import { Cable, Plug, Wifi, Plus } from "lucide-react";

export default function ConnectionsPage() {
  const conns = [
    { name: "تولید MQTT", type: "MQTT", status: "active", last_test: "۱۴۰۵/۰۵/۰۸", latency: "۱۲ms" },
    { name: "API خارجی", type: "REST API", status: "active", last_test: "۱۴۰۵/۰۵/۰۸", latency: "۴۵ms" },
    { name: "S3 Storage", type: "S3", status: "inactive", last_test: "۱۴۰۵/۰۵/۰۱", latency: "-" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">مرکز اتصالات</h1>
          <Button><Plus className="h-4 w-4" /> اتصال جدید</Button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {[
            { type: "اتصال فعال", count: "۲", icon: Plug, color: "text-green-500" },
            { type: "وب‌هوک", count: "۵", icon: Wifi, color: "text-blue-500" },
            { type: "API Key", count: "۳", icon: Cable, color: "text-purple-500" },
          ].map((item) => (
            <Card key={item.type}>
              <CardContent className="p-6 flex items-center gap-3">
                <item.icon className={`h-8 w-8 ${item.color}`} />
                <div>
                  <p className="text-sm text-muted-foreground">{item.type}</p>
                  <p className="text-2xl font-bold">{item.count}</p>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        <Card>
          <CardHeader><CardTitle>اتصالات</CardTitle></CardHeader>
          <CardContent>
            <DataTable
              data={conns}
              columns={[
                { key: "name", title: "نام" },
                { key: "type", title: "نوع" },
                { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
                { key: "last_test", title: "آخرین تست" },
                { key: "latency", title: "تأخیر" },
                { key: "actions", title: "عملیات", render: () => <Button size="sm" variant="outline">تست</Button> },
              ]}
            />
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
