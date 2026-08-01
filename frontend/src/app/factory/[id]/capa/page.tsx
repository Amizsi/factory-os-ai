"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { useState } from "react";
import { capaRequestsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Plus, Shield, CheckCircle, XCircle, BarChart3 } from "lucide-react";

export default function CAPAPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({ queryKey: ["capa", factoryId, search], queryFn: () => capaRequestsAPI.list({ search }).then(r => r.data) });
  const { data: dash } = useQuery({ queryKey: ["capa-dash", factoryId], queryFn: () => capaRequestsAPI.dashboard().then(r => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Shield className="h-6 w-6 text-green-600" /><h1 className="text-2xl font-bold">CAPA</h1></div>
          <Button onClick={() => window.location.href = `/factory/${factoryId}/capa/new`}><Plus className="h-4 w-4" /> CAPA جدید</Button>
        </div>
        {dash && <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">کل</span><p className="text-xl font-bold">{dash.total}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">باز</span><p className="text-xl font-bold text-orange-500">{dash.open}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">بسته شده</span><p className="text-xl font-bold text-green-500">{dash.closed}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">موثر</span><p className="text-xl font-bold text-blue-500">{dash.verified_effective}</p></div>
        </div>}
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی CAPA..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/capa/${item.id}`}
          columns={[
            { key: "title", title: "عنوان", render: (item: any) => <span className="font-medium">{item.title?.slice(0, 60)}</span> },
            { key: "capa_type", title: "نوع", render: (item: any) => <Badge className={item.capa_type === "corrective" ? "bg-red-100 text-red-700" : "bg-blue-100 text-blue-700"}>{item.capa_type_display}</Badge> },
            { key: "status", title: "وضعیت", render: (item: any) => {
              const sc: any = { draft: "bg-gray-100", open: "bg-blue-100 text-blue-700", in_progress: "bg-yellow-100 text-yellow-700", review: "bg-purple-100 text-purple-700", approved: "bg-green-100 text-green-700", implemented: "bg-teal-100 text-teal-700", verified: "bg-emerald-100 text-emerald-700", closed: "bg-gray-200" };
              return <Badge className={sc[item.status] || ""}>{item.status_display}</Badge>;
            }},
            { key: "priority", title: "اولویت", render: (item: any) => <Badge className={item.priority === "critical" ? "bg-red-500 text-white" : item.priority === "high" ? "bg-orange-500 text-white" : "bg-yellow-500"}>{item.priority_display}</Badge> },
            { key: "source", title: "منبع" },
            { key: "assigned_to_name", title: "مسئول" },
            { key: "target_date", title: "مهلت", render: (item: any) => item.target_date ? <span className="text-xs">{new Date(item.target_date).toLocaleDateString("fa-IR")}</span> : "-" },
          ]}
        />
      </div>
    </AppShell>
  );
}
