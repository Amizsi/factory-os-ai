"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { useState } from "react";
import { incidentsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Plus, BarChart3, AlertTriangle } from "lucide-react";

export default function IncidentsPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({ queryKey: ["incidents", factoryId, search], queryFn: () => incidentsAPI.list({ search }).then(r => r.data) });
  const { data: dash } = useQuery({ queryKey: ["incident-dash", factoryId], queryFn: () => incidentsAPI.dashboard().then(r => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><AlertTriangle className="h-6 w-6 text-orange-500" /><h1 className="text-2xl font-bold">مدیریت حوادث</h1></div>
          <Button onClick={() => window.location.href = `/factory/${factoryId}/incidents/new`}><Plus className="h-4 w-4" /> حادثه جدید</Button>
        </div>
        {dash && <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">کل</span><p className="text-2xl font-bold">{dash.total}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">باز</span><p className="text-2xl font-bold text-red-500">{dash.open}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">SLA نقض شده</span><p className="text-2xl font-bold text-orange-500">{dash.sla_breached}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">رفع شده امروز</span><p className="text-2xl font-bold text-green-500">{dash.resolved_today}</p></div>
        </div>}
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی حوادث..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/incidents/${item.id}`}
          columns={[
            { key: "title", title: "عنوان", render: (item: any) => <span className="font-medium">{item.title?.slice(0, 60)}</span> },
            { key: "priority", title: "اولویت", render: (item: any) => {
              const pc: any = { critical: "bg-red-500 text-white", high: "bg-orange-500 text-white", medium: "bg-yellow-500", low: "bg-blue-500" };
              return <Badge className={pc[item.priority] || ""}>{item.priority_display}</Badge>;
            }},
            { key: "status", title: "وضعیت", render: (item: any) => {
              const sc: any = { new: "bg-gray-100", assigned: "bg-blue-100 text-blue-700", in_progress: "bg-yellow-100 text-yellow-700", resolved: "bg-green-100 text-green-700", closed: "bg-gray-200" };
              return <Badge className={sc[item.status] || ""}>{item.status_display}</Badge>;
            }},
            { key: "category", title: "دسته", render: (item: any) => <span className="text-sm">{item.category_display}</span> },
            { key: "assigned_to_name", title: "اختصاص یافته به" },
            { key: "sla_breached", title: "SLA", render: (item: any) => item.sla_breached ? <Badge className="bg-red-100 text-red-700">نقض شده</Badge> : <Badge className="bg-green-100 text-green-700">در محدوده</Badge> },
            { key: "created_at", title: "تاریخ", render: (item: any) => <span className="text-xs">{new Date(item.created_at).toLocaleDateString("fa-IR")}</span> },
          ]}
        />
      </div>
    </AppShell>
  );
}
