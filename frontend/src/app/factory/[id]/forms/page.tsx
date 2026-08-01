"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { formsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Plus, FileText } from "lucide-react";

export default function FormsListPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["forms", factoryId, search],
    queryFn: () => formsAPI.list({ tenant: factoryId, search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">فرم\u200cها</h1>
        <DataTable data={items} loading={isLoading} searchPlaceholder="جستجوی فرم..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/forms/${item.id}/submissions`}
          actions={<Button onClick={() => window.location.href = `/factory/${factoryId}/forms/new`}><Plus className="h-4 w-4" /> فرم جدید</Button>}
          columns={[
            { key: "name", title: "نام", render: (item) => <div className="flex items-center gap-2"><FileText className="h-4 w-4 text-muted-foreground" /><span className="font-medium">{item.name}</span></div> },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "field_count", title: "فیلدها" },
            { key: "submission_count", title: "ارسال\u200cها" },
            { key: "created_at", title: "تاریخ", render: (item) => item.created_at ? new Date(item.created_at).toLocaleDateString("fa-IR") : "-" },
          ]}
        />
      </div>
    </AppShell>
  );
}
