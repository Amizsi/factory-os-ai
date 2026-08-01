"use client";
import { useQuery } from "@tanstack/react-query";
import { permissionsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { AppShell } from "@/components/layout/app-shell";
import { Key } from "lucide-react";

export default function PermissionsPage() {
  const { data: groups } = useQuery({
    queryKey: ["permission-groups"],
    queryFn: () => permissionsAPI.groups().then((r) => r.data),
  });

  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">مجوزهای سیستم</h1>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {(groups || []).map((group: any) => (
            <Card key={group.group}>
              <CardHeader><CardTitle className="flex items-center gap-2"><Key className="h-5 w-5" /> {group.group}</CardTitle></CardHeader>
              <CardContent>
                <div className="space-y-1">
                  {group.permissions.map((perm: any) => (
                    <div key={perm.code} className="flex items-center justify-between py-1.5">
                      <span className="text-sm">{perm.name}</span>
                      <code className="text-xs text-muted-foreground">{perm.code}</code>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
