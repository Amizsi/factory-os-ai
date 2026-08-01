"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { plcsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, Hash } from "lucide-react";

export default function PlcTagsPage() {
  const { id: factoryId, plcId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["plc-tags", plcId, search],
    queryFn: () => plcsAPI.tags(plcId as string, { search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <Button variant="ghost" onClick={() => window.history.back()}><ArrowLeft className="h-4 w-4" /></Button>
          <h1 className="text-2xl font-bold">Tag\u200cهای PLC</h1>
        </div>
        <DataTable
          data={items} loading={isLoading} searchPlaceholder="جستجوی Tag..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/tags/${item.id}`}
          columns={[
            { key: "name", title: "نام", render: (item) => (
              <div className="flex items-center gap-2"><Hash className="h-4 w-4 text-muted-foreground" /><span className="font-medium">{item.name}</span></div>
            )},
            { key: "address", title: "آدرس" },
            { key: "data_type", title: "نوع داده" },
            { key: "unit", title: "واحد" },
            { key: "value", title: "مقدار فعلی" },
          ]}
        />
      </div>
    </AppShell>
  );
}
