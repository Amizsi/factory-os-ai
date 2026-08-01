"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { providerAPI } from "@/lib/api";
import { Server, ArrowLeft, Activity, Wifi, WifiOff, Trash2 } from "lucide-react";

export default function ProviderDetailPage() {
  const { id: factoryId, providerId } = useParams();
  const router = useRouter();
  const { data: p } = useQuery({ queryKey: ["provider", providerId], queryFn: () => providerAPI.get(providerId as string).then(r => r.data) });
  if (!p) return <AppShell><div className="p-6">بارگذاری...</div></AppShell>;

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="cursor-pointer" onClick={() => router.back()}><ArrowLeft className="h-5 w-5" /></span>
            {p.status === "active" ? <Wifi className="h-5 w-5 text-green-500" /> : <WifiOff className="h-5 w-5 text-red-500" />}
            <h1 className="text-2xl font-bold">{p.name}</h1>
            <Badge variant={p.status === "active" ? "success" : p.status === "error" ? "destructive" : "default"}>{p.status}</Badge>
          </div>
          <Button variant="danger" onClick={() => {}}><Trash2 className="h-4 w-4 ml-1" /> حذف</Button>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle>مشخصات</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              <FieldRow label="نوع" value={p.provider_type_display || p.provider_type} />
              <FieldRow label="مدل پیش‌فرض" value={p.default_model || "-"} />
              <FieldRow label="Base URL" value={p.base_url || "-"} />
              <FieldRow label="نسخه" value={p.version || "-"} />
              <FieldRow label="منطقه" value={p.region || "-"} />
              <FieldRow label="اولویت" value={String(p.priority)} />
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>محدودیت‌ها و هزینه</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              <FieldRow label="هزینه ورودی" value={`$${p.cost_per_1k_input || 0}/1K`} />
              <FieldRow label="هزینه خروجی" value={`$${p.cost_per_1k_output || 0}/1K`} />
              <FieldRow label="RPM" value={String(p.rate_limit_rpm || "نامحدود")} />
              <FieldRow label="TPM" value={String(p.rate_limit_tpm || "نامحدود")} />
              <FieldRow label="تلاش مجدد" value={String(p.retry_count)} />
              {p.last_health_check && <FieldRow label="آخرین بررسی سلامت" value={new Date(p.last_health_check).toLocaleString("fa-IR")} />}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}

function FieldRow({ label, value }: { label: string; value: string }) {
  return <div className="flex justify-between border-b pb-1"><span className="text-xs text-muted-foreground">{label}</span><span className="text-sm font-medium">{value}</span></div>;
}
