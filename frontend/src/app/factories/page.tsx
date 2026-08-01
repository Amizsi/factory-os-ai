"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { tenantsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Plus, Factory } from "lucide-react";

export default function FactoriesPage() {
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["tenants", search],
    queryFn: () => tenantsAPI.list({ search }).then((r) => r.data),
  });

  const factories = data?.data || data || [];

  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">مدیریت کارخانه‌ها</h1>

        <DataTable
          data={Array.isArray(factories) ? factories : []}
          loading={isLoading}
          searchPlaceholder="جستجوی کارخانه..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factories/${item.id}`}
          actions={
            <Button onClick={() => window.location.href = "/factories/new"}>
              <Plus className="h-4 w-4" /> کارخانه جدید
            </Button>
          }
          columns={[
            { key: "name", title: "نام", render: (item) => (
              <div className="flex items-center gap-2">
                <Factory className="h-4 w-4 text-muted-foreground" />
                <span className="font-medium">{item.name}</span>
              </div>
            )},
            { key: "code", title: "کد" },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "user_count", title: "کاربران" },
            { key: "created_at", title: "تاریخ ایجاد", render: (item) => new Date(item.created_at).toLocaleDateString("fa-IR") },
          ]}
        />
      </div>
    </AppShell>
  );
}
