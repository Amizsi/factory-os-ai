"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { tagsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { DataTable } from "@/components/ui/data-table";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, Hash, TrendingUp } from "lucide-react";

export default function TagDetailPage() {
  const { id: factoryId, tagId } = useParams();
  const [writeValue, setWriteValue] = useState("");
  const { data: tag, isLoading, refetch } = useQuery({
    queryKey: ["tag", tagId],
    queryFn: () => tagsAPI.detail(tagId as string).then((r) => r.data),
  });
  const { data: history } = useQuery({
    queryKey: ["tag-history", tagId],
    queryFn: () => tagsAPI.history(tagId as string, { limit: 50 }).then((r) => r.data),
  });
  const { data: stats } = useQuery({
    queryKey: ["tag-stats", tagId],
    queryFn: () => tagsAPI.statistics(tagId as string).then((r) => r.data),
  });
  const historyItems = Array.isArray(history?.data || history) ? (history?.data || history || []) : [];
  const handleWrite = async () => {
    if (!writeValue) return;
    try { await tagsAPI.write(tagId as string, parseFloat(writeValue)); refetch(); alert("مقدار با موفقیت نوشته شد"); } catch { alert("خطا در نوشتن مقدار"); }
  };
  if (isLoading) return (
    <AppShell><div className="space-y-6">
      <div className="skeleton h-8 w-48" /><div className="grid grid-cols-1 lg:grid-cols-3 gap-6">{Array.from({ length: 3 }).map((_, i) => <div key={i} className="skeleton h-48 rounded-xl" />)}</div>
    </div></AppShell>
  );
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <Button variant="ghost" onClick={() => window.history.back()}><ArrowLeft className="h-4 w-4" /></Button>
          <Hash className="h-6 w-6 text-primary" />
          <div><h1 className="text-2xl font-bold">{tag?.name}</h1><p className="text-sm text-muted-foreground">{tag?.address} \u2022 {tag?.data_type}</p></div>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Card><CardHeader><CardTitle>اطلاعات Tag</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">آدرس</span><span className="text-sm">{tag?.address}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">نوع داده</span><span className="text-sm">{tag?.data_type}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">واحد</span><span className="text-sm">{tag?.unit || "-"}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">مقدار فعلی</span><span className="text-lg font-bold font-mono">{tag?.value ?? "-"}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">کیفیت</span><span className="text-sm">{tag?.quality === "good" ? "خوب" : "ضعیف"}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">آخرین به\u200cروزرسانی</span><span className="text-sm">{tag?.updated_at ? new Date(tag.updated_at).toLocaleDateString("fa-IR") : "-"}</span></div>
            </CardContent>
          </Card>
          <Card><CardHeader><CardTitle>آمار</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">میانگین</span><span className="text-sm">{stats?.avg ?? "-"}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">حداقل</span><span className="text-sm">{stats?.min ?? "-"}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">حداکثر</span><span className="text-sm">{stats?.max ?? "-"}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">انحراف معیار</span><span className="text-sm">{stats?.stddev ?? "-"}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">تعداد نمونه</span><span className="text-sm">{stats?.count ?? 0}</span></div>
            </CardContent>
          </Card>
          <Card><CardHeader><CardTitle>نوشتن مقدار</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              <Input type="number" value={writeValue} onChange={(e) => setWriteValue(e.target.value)} placeholder="مقدار جدید..." />
              <Button className="w-full" onClick={handleWrite} disabled={!writeValue}>نوشتن</Button>
            </CardContent>
          </Card>
        </div>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>تاریخچه مقادیر</CardTitle>
            <Button variant="outline" size="sm" onClick={() => window.location.href = `/factory/${factoryId}/tags/${tagId}/analyze`}>
              <TrendingUp className="h-4 w-4" /> تحلیل
            </Button>
          </CardHeader>
          <CardContent>
            <DataTable data={historyItems} loading={isLoading}
              columns={[
                { key: "timestamp", title: "زمان", render: (item) => item.timestamp ? new Date(item.timestamp).toLocaleDateString("fa-IR") : "-" },
                { key: "value", title: "مقدار", render: (item) => <span className="font-mono">{item.value}</span> },
                { key: "quality", title: "کیفیت" },
              ]}
            />
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
