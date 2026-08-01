"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { Building2, Plus, ChevronLeft, Users } from "lucide-react";

export default function OrganizationPage() {
  const units = [
    { name: "شرکت فولاد", type: "شرکت", manager: "رضا محمدی", count: 42 },
    { name: "── دپارتمان تولید", type: "دپارتمان", manager: "علی احمدی", count: 15 },
    { name: "── ── واحد A", type: "واحد", manager: "سام رضایی", count: 8 },
    { name: "── ── واحد B", type: "واحد", manager: "نیما کریمی", count: 7 },
    { name: "── دپارتمان مهندسی", type: "دپارتمان", manager: "مریم حسینی", count: 12 },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">ساختار سازمانی</h1>
          <Button><Plus className="h-4 w-4" /> واحد جدید</Button>
        </div>

        <Card>
          <CardContent className="p-0">
            <div className="divide-y divide-border">
              {units.map((unit, i) => (
                <div key={i} className="flex items-center justify-between px-6 py-4 hover:bg-muted/30 cursor-pointer">
                  <div className="flex items-center gap-3">
                    <Building2 className="h-5 w-5 text-muted-foreground" />
                    <div>
                      <p className="text-sm font-medium">{unit.name}</p>
                      <div className="flex items-center gap-3 text-xs text-muted-foreground">
                        <span>{unit.type}</span>
                        <span>مدیر: {unit.manager}</span>
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <div className="flex items-center gap-1 text-sm text-muted-foreground">
                      <Users className="h-4 w-4" />
                      {unit.count}
                    </div>
                    <ChevronLeft className="h-4 w-4 text-muted-foreground" />
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
