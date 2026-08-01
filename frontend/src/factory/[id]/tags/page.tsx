"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { tagsAPI, tagGroupsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { AppShell } from "@/components/layout/app-shell";
import { Hash } from "lucide-react";

export default function TagBrowserPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const [groupFilter, setGroupFilter] = useState("");
  const { data: tags, isLoading } = useQuery({
    queryKey: ["tags", factoryId, search, groupFilter],
    queryFn: () => tagsAPI.list({ tenant: factoryId, search, group: groupFilter || undefined }).then((r) => r.data),
  });
  const { data: groups } = useQuery({
    queryKey: ["tag-groups", factoryId],
    queryFn: () => tagGroupsAPI.list({ tenant: factoryId }).then((r) => r.data),
  });
  const items = Array.isArray(tags?.data || tags) ? (tags?.data || tags || []) : [];
  const groupList = Array.isArray(groups?.data || groups) ? (groups?.data || groups || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">مرورگر Tag</h1>
          <div className="flex items-center gap-2">
            <select className="h-10 rounded-lg border border-border bg-background px-3 text-sm" value={groupFilter} onChange={(e) => setGroupFilter(e.target.value)}>
              <option value="">همه گروه\u200cها</option>
              {groupList.map((g: any) => <option key={g.id} value={g.id}>{g.name}</option>)}
            </select>
          </div>
        </div>
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی Tag..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/tags/${item.id}`}
          columns={[
            { key: "name", title: "نام", render: (item) => <div className="flex items-center gap-2"><Hash className="h-4 w-4 text-muted-foreground" /><span className="font-medium">{item.name}</span></div> },
            { key: "address", title: "آدرس" },
            { key: "data_type", title: "نوع داده" },
            { key: "value", title: "مقدار", render: (item) => <span className="font-mono">{item.value ?? "-"}</span> },
            { key: "unit", title: "واحد" },
            { key: "quality", title: "کیفیت", render: (item) => item.quality === "good" ? <span className="text-green-600">خوب</span> : <span className="text-red-600">ضعیف</span> },
          ]}
        />
      </div>
    </AppShell>
  );
}
