"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { orgTreeAPI, companyAPI, factorySiteAPI, buildingAPI, floorAPI, departmentAPI, sectionAPI } from "@/lib/api";
import { Building2, Layers, GitBranch, ChevronRight, Plus } from "lucide-react";
import { useState } from "react";

export default function OrganizationPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: tree } = useQuery({ queryKey: ["org-tree", factoryId], queryFn: () => orgTreeAPI.get().then(r => r.data) });
  const { data: companies } = useQuery({ queryKey: ["companies"], queryFn: () => companyAPI.list().then(r => r.data) });
  const { data: sites } = useQuery({ queryKey: ["sites"], queryFn: () => factorySiteAPI.list().then(r => r.data) });
  const companiesList = Array.isArray(companies?.results || companies) ? (companies?.results || companies || []) : [];
  const sitesList = Array.isArray(sites?.results || sites) ? (sites?.results || sites || []) : [];
  const treeData = tree?.tree || tree || [];

  const renderTree = (nodes: any[], depth = 0) => (
    <ul className="space-y-1" style={{ marginRight: depth * 24 }}>
      {nodes.map((n: any, i: number) => (
        <li key={n.id || i}>
          <div className="flex items-center gap-2 p-2 hover:bg-muted/50 rounded-lg cursor-pointer transition-colors">
            {n.type === "company" ? <Building2 className="h-4 w-4 text-blue-500" /> :
             n.type === "site" ? <Building2 className="h-4 w-4 text-green-500" /> :
             n.type === "building" ? <Layers className="h-4 w-4 text-amber-500" /> :
             <GitBranch className="h-4 w-4 text-gray-500" />}
            <span className="text-sm font-medium">{n.name || n.title}</span>
            {n.type && <span className="text-xs text-muted-foreground bg-muted px-1.5 py-0.5 rounded">{n.type}</span>}
          </div>
          {n.children && n.children.length > 0 && renderTree(n.children, depth + 1)}
        </li>
      ))}
    </ul>
  );

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Building2 className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">ساختار سازمانی</h1></div>
          <Button onClick={() => {}}><Plus className="h-4 w-4 ml-1" />新增</Button>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <Card>
              <CardHeader><CardTitle>درخت سازمان</CardTitle></CardHeader>
              <CardContent>
                {treeData.length === 0 ? <p className="text-muted-foreground">درختی یافت نشد</p> : renderTree(treeData)}
              </CardContent>
            </Card>
          </div>
          <div className="space-y-4">
            <Card><CardHeader><CardTitle>شرکت‌ها</CardTitle></CardHeader>
              <CardContent>{companiesList.map((c: any) => <div key={c.id} className="flex items-center justify-between p-2 border-b last:border-0"><span>{c.name}</span><span className="text-xs text-muted-foreground">{c.code}</span></div>)}</CardContent>
            </Card>
            <Card><CardHeader><CardTitle>سایت‌ها</CardTitle></CardHeader>
              <CardContent>{sitesList.map((s: any) => <div key={s.id} className="flex items-center justify-between p-2 border-b last:border-0"><span>{s.name}</span><span className="text-xs text-muted-foreground">{s.city || ""}</span></div>)}</CardContent>
            </Card>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
