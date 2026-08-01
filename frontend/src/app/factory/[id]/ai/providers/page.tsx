"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { providerAPI } from "@/lib/api";
import { Activity, Plus, Server, Wifi, WifiOff, ArrowLeft } from "lucide-react";

export default function ProvidersPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: provRes } = useQuery({ queryKey: ["providers"], queryFn: () => providerAPI.list().then(r => r.data) });
  const providers = Array.isArray(provRes?.results || provRes) ? (provRes?.results || provRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Server className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">ارائه‌دهندگان AI</h1></div>
          <Button onClick={() => router.push(`/factory/${factoryId}/ai/providers/new`)}><Plus className="h-4 w-4 ml-1" /> جدید</Button>
        </div>
        <div className="grid gap-4">
          {providers.length === 0 ? <p className="text-muted-foreground">هیچ ارائه‌دهنده‌ای تعریف نشده</p> : providers.map((p: any) => (
            <Card key={p.id} className="cursor-pointer hover:shadow-lg transition-shadow" onClick={() => router.push(`/factory/${factoryId}/ai/providers/${p.id}`)}>
              <CardContent className="flex items-center justify-between p-4">
                <div className="flex items-center gap-3">
                  {p.status === "active" ? <Wifi className="h-5 w-5 text-green-500" /> : <WifiOff className="h-5 w-5 text-red-500" />}
                  <div><p className="font-bold">{p.name}</p><p className="text-xs text-muted-foreground">{p.provider_type_display || p.provider_type}</p></div>
                </div>
                <div className="flex items-center gap-3">
                  <span className="text-xs text-muted-foreground">{p.default_model || "-"}</span>
                  <Badge variant={p.status === "active" ? "success" : p.status === "error" ? "destructive" : "default"}>{p.status}</Badge>
                  <span className="text-xs text-muted-foreground">اولویت: {p.priority}</span>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
