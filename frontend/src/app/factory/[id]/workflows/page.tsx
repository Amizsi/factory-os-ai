"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { useState } from "react";
import { workflowsAPI, workflowInstancesAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Plus, GitBranch, Play, BarChart3 } from "lucide-react";

export default function WorkflowsPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({ queryKey: ["workflows", factoryId, search], queryFn: () => workflowsAPI.list({ search }).then(r => r.data) });
  const { data: dash } = useQuery({ queryKey: ["wf-dash", factoryId], queryFn: () => workflowInstancesAPI.dashboard().then(r => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><GitBranch className="h-6 w-6 text-purple-500" /><h1 className="text-2xl font-bold">گردش کار</h1></div>
          <Button onClick={() => window.location.href = `/factory/${factoryId}/workflows/new`}><Plus className="h-4 w-4" /> گردش کار جدید</Button>
        </div>
        {dash && <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">کل</span><p className="text-xl font-bold">{dash.total}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">فعال</span><p className="text-xl font-bold text-blue-500">{dash.active}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">تکمیل شده</span><p className="text-xl font-bold text-green-500">{dash.completed}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">رد شده</span><p className="text-xl font-bold text-red-500">{dash.rejected}</p></div>
          <div className="p-3 border rounded-lg"><span className="text-xs text-muted-foreground">وظایف من</span><p className="text-xl font-bold text-purple-500">{dash.my_active}</p></div>
        </div>}
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی گردش کار..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/workflows/${item.id}`}
          columns={[
            { key: "name", title: "نام", render: (item: any) => <span className="font-medium">{item.name}</span> },
            { key: "code", title: "کد" },
            { key: "version", title: "نسخه" },
            { key: "status", title: "وضعیت", render: (item: any) => <Badge className={item.status === "active" ? "bg-green-100 text-green-700" : "bg-gray-100"}>{item.status_display}</Badge> },
            { key: "trigger_type", title: "محرک", render: (item: any) => <span className="text-sm">{item.trigger_type || "-"}</span> },
            { key: "timeout_hours", title: "مهلت (ساعت)" },
          ]}
        />
      </div>
    </AppShell>
  );
}
