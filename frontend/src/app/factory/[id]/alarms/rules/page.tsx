"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { useState } from "react";
import { alarmRulesAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Plus, Power, PowerOff, BarChart3 } from "lucide-react";

export default function AlarmRulesPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({ queryKey: ["alarm-rules", factoryId, search], queryFn: () => alarmRulesAPI.list({ search }).then(r => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">قوانین هشدار</h1>
          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={() => window.location.href = `/factory/${factoryId}/alarms`}><BarChart3 className="h-4 w-4" /> داشبورد</Button>
            <Button onClick={() => window.location.href = `/factory/${factoryId}/alarms/rules/builder`}><Plus className="h-4 w-4" /> قانون جدید</Button>
          </div>
        </div>
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی قوانین..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/alarms/rules/${item.id}`}
          actions={null}
          columns={[
            { key: "name", title: "نام", render: (item: any) => <span className="font-medium">{item.name}</span> },
            { key: "severity", title: "شدت", render: (item: any) => {
              const colors: any = { disaster: "bg-red-600 text-white", critical: "bg-red-500 text-white", high: "bg-orange-500 text-white", medium: "bg-yellow-500", low: "bg-blue-500", info: "bg-gray-500" };
              return <Badge className={colors[item.severity] || ""}>{item.severity_display}</Badge>;
            }},
            { key: "category", title: "دسته", render: (item: any) => <span className="text-sm">{item.category_display}</span> },
            { key: "is_active", title: "وضعیت", render: (item: any) => item.is_active ? <Power className="h-4 w-4 text-green-500" /> : <PowerOff className="h-4 w-4 text-red-500" /> },
            { key: "trigger_count", title: "فعال‌سازی", render: (item: any) => <span className="text-sm">{item.trigger_count}</span> },
            { key: "created_at", title: "تاریخ", render: (item: any) => <span className="text-xs text-muted-foreground">{new Date(item.created_at).toLocaleDateString("fa-IR")}</span> },
          ]}
        />
      </div>
    </AppShell>
  );
}
