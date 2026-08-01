"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { datasetsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { AppShell } from "@/components/layout/app-shell";
import { Database, HardDrive, Table, BarChart3, Activity } from "lucide-react";

export default function WarehousePage() {
  const { id: factoryId } = useParams();
  const { data } = useQuery({ queryKey: ["datasets", factoryId], queryFn: () => datasetsAPI.list({ tenant: factoryId }).then((r) => r.data) });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  const totalRows = items.reduce((s: number, ds: any) => s + (ds.row_count || 0), 0);
  const totalSize = items.reduce((s: number, ds: any) => s + (ds.size_mb || 0), 0);
  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">انبار داده</h1>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricsCard title="دیتاست\u200cها" value={items.length} icon={<Table className="h-5 w-5" />} />
          <MetricsCard title="ردیف\u200cها" value={totalRows} icon={<Database className="h-5 w-5" />} />
          <MetricsCard title="حافظه" value={totalSize + " MB"} icon={<HardDrive className="h-5 w-5" />} />
          <MetricsCard title="کیفیت داده" value="-" icon={<BarChart3 className="h-5 w-5" />} />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card><CardHeader><CardTitle>برنامه به\u200cروزرسانی</CardTitle></CardHeader>
            <CardContent className="text-sm text-muted-foreground">
              <div className="flex justify-between"><span>دیتاست\u200cهای خودکار</span><span>{items.filter((i: any) => i.auto_refresh).length} فعال</span></div>
            </CardContent>
          </Card>
          <Card><CardHeader><CardTitle>کیفیت داده</CardTitle></CardHeader>
            <CardContent className="flex items-center justify-center h-32 text-muted-foreground">
              <div className="text-center"><Activity className="h-10 w-10 mx-auto mb-2 opacity-50" /><p className="text-sm">داشبورد کیفیت داده</p></div>
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
