"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { alarmsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, Bell, CheckCircle } from "lucide-react";

export default function MonitoringAlarmsPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading, refetch } = useQuery({ queryKey: ["alarms-all", factoryId, search], queryFn: () => alarmsAPI.list({ search }).then((r) => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  const handleAck = async (id: string) => { await alarmsAPI.acknowledge(id); refetch(); };
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => window.history.back()} className="rounded-lg p-1.5 hover:bg-muted"><ArrowLeft className="h-4 w-4" /></button>
          <Bell className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">مرکز آلارم</h1>
        </div>
        <DataTable data={items} loading={isLoading} searchPlaceholder="جستجوی آلارم..." onSearch={setSearch}
          columns={[
            { key: "name", title: "نام", render: (item) => <span className="font-medium">{item.name}</span> },
            { key: "severity", title: "شدت", render: (item) => <StatusBadge status={item.severity === "critical" ? "suspended" : item.severity === "warning" ? "pending" : "active"} /> },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "triggered_at", title: "زمان", render: (item) => item.triggered_at ? new Date(item.triggered_at).toLocaleDateString("fa-IR") : "-" },
            { key: "actions", title: "عملیات", render: (item) => item.status === "open" ? <Button size="sm" variant="outline" onClick={(e) => { e.stopPropagation(); handleAck(item.id); }}><CheckCircle className="h-3 w-3" /> تایید</Button> : null },
          ]}
        />
      </div>
    </AppShell>
  );
}
