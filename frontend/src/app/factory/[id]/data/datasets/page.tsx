"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { datasetsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Database, RefreshCw, Trash2, Table } from "lucide-react";

export default function DatasetsPage() {
  const { id: factoryId } = useParams();
  const { data, isLoading, refetch } = useQuery({
    queryKey: ["datasets-mng", factoryId],
    queryFn: () => datasetsAPI.list({ tenant: factoryId }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  const handleRefresh = async (id: string) => { try { await datasetsAPI.refresh(id); refetch(); } catch {} };
  const handleDelete = async (id: string) => { if (!confirm("حذف شود؟")) return; try { await datasetsAPI.delete(id); refetch(); } catch {} };
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-2"><Database className="h-6 w-6 text-primary" /><h1 className="text-2xl font-bold">دیتاست\u200cها</h1></div>
        {isLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">{Array.from({ length: 6 }).map((_, i) => <div key={i} className="skeleton h-40 rounded-xl" />)}</div>
        ) : items.length === 0 ? (
          <div className="text-center py-16 text-muted-foreground"><Database className="h-16 w-16 mx-auto mb-4 opacity-30" /><p>دیتاستی یافت نشد</p></div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {items.map((ds: any) => (
              <Card key={ds.id}>
                <CardHeader className="flex flex-row items-center justify-between">
                  <div className="flex items-center gap-2"><Table className="h-5 w-5 text-primary" /><CardTitle className="text-base">{ds.name}</CardTitle></div>
                  <StatusBadge status={ds.status} />
                </CardHeader>
                <CardContent className="space-y-2">
                  <p className="text-xs text-muted-foreground">{ds.description || "-"}</p>
                  <div className="flex justify-between text-sm"><span>{ds.row_count || 0} ردیف</span><span>{ds.field_count || 0} فیلد</span></div>
                  <div className="flex gap-2 pt-2">
                    <Button size="sm" variant="outline" onClick={() => handleRefresh(ds.id)}><RefreshCw className="h-3 w-3" /></Button>
                    <Button size="sm" variant="outline" onClick={() => handleDelete(ds.id)}><Trash2 className="h-3 w-3 text-red-500" /></Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </AppShell>
  );
}
