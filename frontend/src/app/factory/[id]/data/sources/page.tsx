"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { dataSourcesAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Cable } from "lucide-react";

export default function DataSourcesPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["data-sources", factoryId, search],
    queryFn: () => dataSourcesAPI.list({ tenant: factoryId, search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">منابع داده</h1>
        <DataTable data={items} loading={isLoading} searchPlaceholder="جستجوی منبع..."
          onSearch={setSearch}
          columns={[
            { key: "name", title: "نام", render: (item) => <div className="flex items-center gap-2"><Cable className="h-4 w-4 text-muted-foreground" /><span className="font-medium">{item.name}</span></div> },
            { key: "type", title: "نوع" },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
          ]}
        />
      </div>
    </AppShell>
  );
}
