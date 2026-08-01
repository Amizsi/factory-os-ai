"use client";
import { useQuery, useMutation } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { useState } from "react";
import { alarmEventsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { CheckCircle, XCircle, BellOff, RefreshCw, BarChart3 } from "lucide-react";

export default function AlarmEventsPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading, refetch } = useQuery({ queryKey: ["alarm-events-list", factoryId, search], queryFn: () => alarmEventsAPI.list({ search }).then(r => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];

  const ackMutation = useMutation({ mutationFn: (id: string) => alarmEventsAPI.acknowledge(id), onSuccess: () => refetch() });
  const resolveMutation = useMutation({ mutationFn: (id: string) => alarmEventsAPI.resolve(id), onSuccess: () => refetch() });
  const shelveMutation = useMutation({ mutationFn: (id: string) => alarmEventsAPI.shelve(id, { expires_in_minutes: 60 }), onSuccess: () => refetch() });

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">رویدادهای هشدار</h1>
          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={() => refetch()}><RefreshCw className="h-4 w-4" /> به‌روزرسانی</Button>
            <Button variant="outline" onClick={() => window.location.href = `/factory/${factoryId}/alarms`}><BarChart3 className="h-4 w-4" /> داشبورد</Button>
          </div>
        </div>
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی رویدادها..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/alarms/events/${item.id}`}
          columns={[
            { key: "message", title: "پیام", render: (item: any) => <span className="font-medium">{item.message?.slice(0, 60)}</span> },
            { key: "severity", title: "شدت", render: (item: any) => {
              const colors: any = { disaster: "bg-red-600 text-white", critical: "bg-red-500 text-white", high: "bg-orange-500 text-white", medium: "bg-yellow-500", low: "bg-blue-500", info: "bg-gray-500" };
              return <Badge className={colors[item.severity] || ""}>{item.severity_display}</Badge>;
            }},
            { key: "status", title: "وضعیت", render: (item: any) => {
              const sc: any = { active: "bg-red-100 text-red-700", acknowledged: "bg-blue-100 text-blue-700", resolved: "bg-green-100 text-green-700", shelved: "bg-gray-100 text-gray-700" };
              return <Badge className={sc[item.status] || ""}>{item.status_display}</Badge>;
            }},
            { key: "source_name", title: "منبع" },
            { key: "fired_at", title: "زمان", render: (item: any) => <span className="text-xs">{new Date(item.fired_at).toLocaleString("fa-IR")}</span> },
            { key: "actions", title: "عملیات", render: (item: any) => (
              <div className="flex items-center gap-1" onClick={e => e.stopPropagation()}>
                {item.status === "active" && <Button size="sm" variant="ghost" onClick={() => ackMutation.mutate(item.id)} title="تأیید"><CheckCircle className="h-4 w-4 text-blue-500" /></Button>}
                {["active", "acknowledged"].includes(item.status) && <Button size="sm" variant="ghost" onClick={() => resolveMutation.mutate(item.id)} title="رفع"><XCircle className="h-4 w-4 text-green-500" /></Button>}
                {item.status === "active" && <Button size="sm" variant="ghost" onClick={() => shelveMutation.mutate(item.id)} title="تعویق"><BellOff className="h-4 w-4 text-gray-500" /></Button>}
              </div>
            )},
          ]}
        />
      </div>
    </AppShell>
  );
}
