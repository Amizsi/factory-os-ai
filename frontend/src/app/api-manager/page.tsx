"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { DataTable } from "@/components/ui/data-table";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Workflow, Plus, Key, Ban } from "lucide-react";

export default function ApiManagerPage() {
  const apiKeys = [
    { name: "تولید", prefix: "fos_a1b2...", scopes: "factory:read, user:read", rate: "۱۰۰۰/min", status: "active" },
    { name: "توسعه", prefix: "fos_c3d4...", scopes: "*", rate: "۵۰۰۰/min", status: "active" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">مدیریت API</h1>
          <Button><Plus className="h-4 w-4" /> کلید جدید</Button>
        </div>

        <Card>
          <CardHeader><CardTitle>کلیدهای API</CardTitle></CardHeader>
          <CardContent>
            <DataTable
              data={apiKeys}
              columns={[
                { key: "name", title: "نام" },
                { key: "prefix", title: "کلید" },
                { key: "scopes", title: "دسترسی‌ها" },
                { key: "rate", title: "محدودیت" },
                { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
                { key: "actions", title: "عملیات", render: () => (
                  <Button size="sm" variant="ghost"><Ban className="h-4 w-4 text-red-500" /></Button>
                )},
              ]}
            />
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
