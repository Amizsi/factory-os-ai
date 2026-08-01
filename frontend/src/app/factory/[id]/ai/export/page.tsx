"use client";
import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { exportTemplateAPI } from "@/lib/api";
import { Download, FileType, Plus, ArrowLeft, Clock, CheckCircle, XCircle } from "lucide-react";

const FORMATS = [
  { value: "pdf", label: "PDF", icon: "📄" }, { value: "xlsx", label: "Excel", icon: "📊" },
  { value: "csv", label: "CSV", icon: "📋" }, { value: "docx", label: "Word", icon: "📝" },
  { value: "pptx", label: "PowerPoint", icon: "📽" }, { value: "html", label: "HTML", icon: "🌐" },
  { value: "json", label: "JSON", icon: "📦" }, { value: "png", label: "PNG", icon: "🖼" },
  { value: "svg", label: "SVG", icon: "🎨" }, { value: "md", label: "Markdown", icon: "📝" },
  { value: "sql", label: "SQL", icon: "🗄" }, { value: "zip", label: "ZIP", icon: "🗜" },
];

export default function ExportPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const [sourceType, setSourceType] = useState("");
  const [format, setFormat] = useState("pdf");
  const { data: tmplRes } = useQuery({ queryKey: ["export-templates"], queryFn: () => exportTemplateAPI.list().then(r => r.data) });
  const templates = Array.isArray(tmplRes?.results || tmplRes) ? (tmplRes?.results || tmplRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Download className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">مرکز خروجی</h1></div>
        </div>
        <Card>
          <CardHeader><CardTitle>خروجی جدید</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div><label className="text-sm font-medium mb-1 block">منبع</label>
              <select className="w-full p-2 border rounded-lg bg-background" value={sourceType} onChange={e => setSourceType(e.target.value)}>
                <option value="">انتخاب منبع...</option>
                <option value="dashboard">داشبورد</option>
                <option value="chart">نمودار</option>
                <option value="table">جدول</option>
                <option value="dataset">دیتاست</option>
                <option value="report">گزارش</option>
                <option value="analytics">تحلیل</option>
              </select>
            </div>
            <div><label className="text-sm font-medium mb-1 block">فرمت</label>
              <div className="grid grid-cols-4 md:grid-cols-6 gap-2">
                {FORMATS.map(f => (
                  <button key={f.value} className={`p-3 text-center rounded-lg border transition-colors ${format === f.value ? "bg-primary text-white border-primary" : "hover:bg-muted"}`} onClick={() => setFormat(f.value)}>
                    <div className="text-lg">{f.icon}</div>
                    <div className="text-xs mt-1">{f.label}</div>
                  </button>
                ))}
              </div>
            </div>
            <Button><Download className="h-4 w-4 ml-1" /> خروجی بگیر</Button>
          </CardContent>
        </Card>
        {templates.length > 0 && (
          <Card>
            <CardHeader><CardTitle>قالب‌های ذخیره شده</CardTitle></CardHeader>
            <CardContent className="space-y-2">
              {templates.map((t: any) => (
                <div key={t.id} className="flex items-center justify-between p-2 border rounded-lg">
                  <span className="font-medium">{t.name}</span>
                  <Badge>{t.format}</Badge>
                </div>
              ))}
            </CardContent>
          </Card>
        )}
      </div>
    </AppShell>
  );
}
