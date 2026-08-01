"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { tagGroupsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { FolderOpen, Plus, Trash2 } from "lucide-react";

export default function TagGroupsPage() {
  const { id: factoryId } = useParams();
  const [newName, setNewName] = useState("");
  const { data, isLoading, refetch } = useQuery({
    queryKey: ["tag-groups", factoryId],
    queryFn: () => tagGroupsAPI.list({ tenant: factoryId }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  const handleCreate = async () => {
    if (!newName) return;
    try { await tagGroupsAPI.create({ name: newName, tenant: factoryId }); setNewName(""); refetch(); } catch { alert("خطا در ایجاد گروه"); }
  };
  const handleDelete = async (id: string) => {
    if (!confirm("حذف شود؟")) return;
    try { await tagGroupsAPI.delete(id); refetch(); } catch { alert("خطا در حذف"); }
  };
  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">گروه\u200cهای Tag</h1>
        <div className="flex items-center gap-2 max-w-md">
          <Input value={newName} onChange={(e) => setNewName(e.target.value)} placeholder="نام گروه جدید..." />
          <Button onClick={handleCreate} disabled={!newName}><Plus className="h-4 w-4" /> ایجاد</Button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {isLoading ? Array.from({ length: 6 }).map((_, i) => <div key={i} className="skeleton h-32 rounded-xl" />) :
            items.length === 0 ? <p className="text-muted-foreground col-span-3 text-center py-12">گروهی یافت نشد</p> :
            items.map((group: any) => (
              <Card key={group.id}>
                <CardHeader className="flex flex-row items-center justify-between">
                  <div className="flex items-center gap-2"><FolderOpen className="h-5 w-5 text-primary" /><CardTitle className="text-base">{group.name}</CardTitle></div>
                  <Button variant="ghost" size="sm" onClick={() => handleDelete(group.id)}><Trash2 className="h-4 w-4 text-red-500" /></Button>
                </CardHeader>
                <CardContent><p className="text-sm text-muted-foreground">{group.tag_count || 0} Tag</p></CardContent>
              </Card>
            ))
          }
        </div>
      </div>
    </AppShell>
  );
}
