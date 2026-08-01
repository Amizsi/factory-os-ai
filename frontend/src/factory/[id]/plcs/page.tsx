"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { plcsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Plus, Cpu, Wifi, WifiOff } from "lucide-react";

export default function PlcListPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["plcs", factoryId, search],
    queryFn: () => plcsAPI.list({ tenant: factoryId, search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">مدیریت PLC\u200cها</h1>
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی PLC..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/plcs/${item.id}`}
          actions={<Button onClick={() => window.location.href = `/factory/${factoryId}/plcs/new`}><Plus className="h-4 w-4" /> PLC جدید</Button>}
          columns={[
            { key: "name", title: "نام", render: (item) => (
              <div className="flex items-center gap-2">
                <Cpu className="h-4 w-4 text-muted-foreground" />
                <span className="font-medium">{item.name}</span>
              </div>
            )},
            { key: "protocol", title: "پروتکل" },
            { key: "ip_address", title: "آدرس" },
            { key: "status", title: "وضعیت", render: (item) => (
              <span className="inline-flex items-center gap-1">
                {item.is_online ? <Wifi className="h-3 w-3 text-green-500" /> : <WifiOff className="h-3 w-3 text-red-500" />}
                <StatusBadge status={item.is_online ? "active" : "inactive"} />
              </span>
            )},
            { key: "tag_count", title: "Tag\u200cها" },
          ]}
        />
      </div>
    </AppShell>
  );
}
