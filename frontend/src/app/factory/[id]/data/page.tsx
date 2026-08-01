"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { datasetsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { Database, RefreshCw } from "lucide-react";

export default function DataExplorerPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading, refetch } = useQuery({
    queryKey: ["datasets", factoryId, search],
    queryFn: () => datasetsAPI.list({ tenant: factoryId, search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">کاوشگر داده</h1>
          <Button variant="outline" onClick={() => refetch()}><RefreshCw className="h-4 w-4" /></Button>
        </div>
        <DataTable data={items} loading={isLoading} searchPlaceholder="جستجوی دیتاست..."
          onSearch={setSearch}
          columns={[
            { key: "name", title: "نام", render: (item) => <div className="flex items-center gap-2"><Database className="h-4 w-4 text-primary" /><span className="font-medium">{item.name}</span></div> },
            { key: "source_type", title: "نوع منبع" },
            { key: "row_count", title: "ردیف" },
            { key: "last_refreshed", title: "آخرین به\u200cروزرسانی", render: (item) => item.last_refreshed ? new Date(item.last_refreshed).toLocaleDateString("fa-IR") : "-" },
          ]}
        />
      </div>
    </AppShell>
  );
}
