"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { datasetsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { Play } from "lucide-react";

export default function QueriesPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["saved-queries", factoryId, search],
    queryFn: () => datasetsAPI.list({ tenant: factoryId, search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">کوئری\u200cهای ذخیره شده</h1>
        <DataTable data={items} loading={isLoading} searchPlaceholder="جستجوی کوئری..."
          onSearch={setSearch}
          columns={[
            { key: "name", title: "نام", render: (item) => <span className="font-medium">{item.name}</span> },
            { key: "query", title: "کوئری", render: (item) => <code className="text-xs text-muted-foreground">{item.query?.substring(0, 50)}...</code> },
            { key: "actions", title: "عملیات", render: (item) => <Button size="sm" variant="ghost"><Play className="h-3 w-3" /></Button> },
          ]}
        />
      </div>
    </AppShell>
  );
}
