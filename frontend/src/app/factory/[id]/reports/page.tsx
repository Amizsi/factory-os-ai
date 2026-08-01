"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { reportsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Plus, FileText } from "lucide-react";

export default function ReportsListPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["reports", factoryId, search],
    queryFn: () => reportsAPI.list({ tenant: factoryId, search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">مرکز گزارشات</h1>
        <DataTable data={items} loading={isLoading} searchPlaceholder="جستجوی گزارش..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = "/factory/" + factoryId + "/reports/" + item.id}
          actions={<Button onClick={() => window.location.href = "/factory/" + factoryId + "/reports/new"}><Plus className="h-4 w-4" /> گزارش جدید</Button>}
          columns={[
            { key: "name", title: "نام", render: (item) => <div className="flex items-center gap-2"><FileText className="h-4 w-4 text-muted-foreground" /><span className="font-medium">{item.name}</span></div> },
            { key: "type", title: "نوع" },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "created_at", title: "تاریخ", render: (item) => item.created_at ? new Date(item.created_at).toLocaleDateString("fa-IR") : "-" },
          ]}
        />
      </div>
    </AppShell>
  );
}
