"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { formsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, FileText, BarChart3 } from "lucide-react";

export default function FormSubmissionsPage() {
  const { id: factoryId, formId } = useParams();
  const [search, setSearch] = useState("");
  const { data: form } = useQuery({ queryKey: ["form", formId], queryFn: () => formsAPI.detail(formId as string).then((r) => r.data) });
  const { data, isLoading } = useQuery({
    queryKey: ["form-submissions", formId, search],
    queryFn: () => formsAPI.submissions(formId as string, { search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Button variant="ghost" onClick={() => window.history.back()}><ArrowLeft className="h-4 w-4" /></Button>
            <FileText className="h-6 w-6 text-primary" />
            <div><h1 className="text-2xl font-bold">{form?.name}</h1><p className="text-sm text-muted-foreground">ارسال\u200cها</p></div>
          </div>
          <Button variant="outline" onClick={() => window.location.href = "/factory/" + factoryId + "/forms/" + formId + "/analyze"}>
            <BarChart3 className="h-4 w-4" /> تحلیل
          </Button>
        </div>
        <DataTable data={items} loading={isLoading} searchPlaceholder="جستجو در ارسال\u200cها..."
          onSearch={setSearch}
          columns={[
            { key: "id", title: "شناسه", render: (item) => <span className="font-mono text-xs">#{item.id}</span> },
            { key: "submitted_by", title: "ارسال\u200cکننده" },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "created_at", title: "تاریخ", render: (item) => item.created_at ? new Date(item.created_at).toLocaleDateString("fa-IR") : "-" },
          ]}
        />
      </div>
    </AppShell>
  );
}
