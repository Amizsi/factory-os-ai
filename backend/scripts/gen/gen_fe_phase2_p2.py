"""
FactoryOS Phase 2 FE — Part 2: Tags (remaining) + Forms + Data
"""
import os

OUTPUT = os.path.join("frontend", "src")
def w(path, content):
    full = os.path.join(OUTPUT, "app", path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content.lstrip("\n"))
    print(f"  [OK] {path}")

TAG_DETAIL = r'''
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
'''

TAG_ANALYZE = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { tagsAPI, analysisAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, TrendingUp } from "lucide-react";

export default function TagAnalyzePage() {
  const { tagId } = useParams();
  const { data: tag } = useQuery({ queryKey: ["tag", tagId], queryFn: () => tagsAPI.detail(tagId as string).then((r) => r.data) });
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <Button variant="ghost" onClick={() => window.history.back()}><ArrowLeft className="h-4 w-4" /></Button>
          <TrendingUp className="h-6 w-6 text-primary" />
          <h1 className="text-2xl font-bold">تحلیل {tag?.name || "Tag"}</h1>
        </div>
        <Card><CardHeader><CardTitle>نمودار روند</CardTitle></CardHeader>
          <CardContent className="flex items-center justify-center h-64 text-muted-foreground">
            <div className="text-center">
              <TrendingUp className="h-16 w-16 mx-auto mb-3 opacity-30" />
              <p>نمودار تحلیل Tag</p>
              <p className="text-xs">(پس از اتصال به سرویس نمودار فعال می\u200cشود)</p>
            </div>
          </CardContent>
        </Card>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card><CardHeader><CardTitle>تحلیل آماری</CardTitle></CardHeader>
            <CardContent className="space-y-3 text-sm text-muted-foreground">
              <p>ابزارهای تحلیل پیشرفته به زودی:</p>
              <ul className="space-y-1"><li>\u2022 رگرسیون خطی</li><li>\u2022 پیش\u200cبینی سری زمانی</li><li>\u2022 تشخیص ناهنجاری</li><li>\u2022 تحلیل فوریه</li><li>\u2022 میانگین متحرک</li></ul>
            </CardContent>
          </Card>
          <Card><CardHeader><CardTitle>تحلیل روند</CardTitle></CardHeader>
            <CardContent className="flex items-center justify-center h-48 text-muted-foreground">
              <p className="text-sm">(پس از اتصال به موتور تحلیل)</p>
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
'''

TAG_GROUPS = r'''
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
'''

FORMS_LIST = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { formsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Plus, FileText } from "lucide-react";

export default function FormsListPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["forms", factoryId, search],
    queryFn: () => formsAPI.list({ tenant: factoryId, search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">فرم\u200cها</h1>
        <DataTable data={items} loading={isLoading} searchPlaceholder="جستجوی فرم..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factory/${factoryId}/forms/${item.id}/submissions`}
          actions={<Button onClick={() => window.location.href = `/factory/${factoryId}/forms/new`}><Plus className="h-4 w-4" /> فرم جدید</Button>}
          columns={[
            { key: "name", title: "نام", render: (item) => <div className="flex items-center gap-2"><FileText className="h-4 w-4 text-muted-foreground" /><span className="font-medium">{item.name}</span></div> },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "field_count", title: "فیلدها" },
            { key: "submission_count", title: "ارسال\u200cها" },
            { key: "created_at", title: "تاریخ", render: (item) => item.created_at ? new Date(item.created_at).toLocaleDateString("fa-IR") : "-" },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

FORM_BUILDER = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { formsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, FileText, Plus, Trash2, Save } from "lucide-react";

const fieldTypes = [
  { value: "text", label: "متن" }, { value: "number", label: "عدد" },
  { value: "select", label: "انتخاب" }, { value: "date", label: "تاریخ" },
  { value: "boolean", label: "بله/خیر" }, { value: "textarea", label: "متن طولانی" },
  { value: "photo", label: "عکس" }, { value: "signature", label: "امضا" },
];

export default function FormBuilderPage() {
  const { id: factoryId, formId } = useParams();
  const router = useRouter();
  const isNew = !formId;
  const { data: form } = useQuery({ queryKey: ["form", formId], queryFn: () => formsAPI.detail(formId as string).then((r) => r.data), enabled: !isNew });
  const [title, setTitle] = useState(form?.name || "");
  const [description, setDescription] = useState(form?.description || "");
  const [fields, setFields] = useState<any[]>(form?.fields || [{ name: "field_1", label: "فیلد ۱", type: "text", required: false }]);
  const addField = () => setFields([...fields, { name: "field_" + (fields.length + 1), label: "", type: "text", required: false }]);
  const removeField = (idx: number) => setFields(fields.filter((_, i) => i !== idx));
  const updateField = (idx: number, key: string, value: any) => {
    const updated = [...fields]; updated[idx] = { ...updated[idx], [key]: value }; setFields(updated);
  };
  const handleSave = async () => {
    try {
      const payload = { name: title, description, fields, tenant: factoryId };
      if (isNew) { const { data: newForm } = await formsAPI.create(payload); router.push("/factory/" + factoryId + "/forms/" + newForm.id + "/builder"); }
      else { await formsAPI.update(formId as string, payload); alert("فرم ذخیره شد"); }
    } catch { alert("خطا"); }
  };
  return (
    <AppShell>
      <div className="max-w-4xl mx-auto space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Button variant="ghost" onClick={() => router.back()}><ArrowLeft className="h-4 w-4" /></Button>
            <FileText className="h-6 w-6 text-primary" />
            <h1 className="text-2xl font-bold">{isNew ? "طراحی فرم جدید" : "ویرایش فرم"}</h1>
          </div>
          <Button onClick={handleSave}><Save className="h-4 w-4" /> ذخیره</Button>
        </div>
        <Card><CardHeader><CardTitle>مشخصات</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-1"><label className="text-sm font-medium">عنوان</label><Input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="فرم بازرسی روزانه" /></div>
              <div className="space-y-1"><label className="text-sm font-medium">توضیحات</label><Input value={description} onChange={(e) => setDescription(e.target.value)} placeholder="..." /></div>
            </div>
          </CardContent>
        </Card>
        <Card><CardHeader className="flex flex-row items-center justify-between"><CardTitle>فیلدها</CardTitle><Button variant="outline" size="sm" onClick={addField}><Plus className="h-4 w-4" /></Button></CardHeader>
          <CardContent className="space-y-3">
            {fields.length === 0 ? <p className="text-center text-muted-foreground py-8">فیلدی اضافه نشده</p> :
              fields.map((field, idx) => (
                <div key={idx} className="flex items-start gap-3 rounded-lg border border-border p-4">
                  <div className="flex-1 grid grid-cols-2 md:grid-cols-4 gap-3">
                    <div className="space-y-1"><label className="text-xs">برچسب</label><Input size={1} value={field.label} onChange={(e) => updateField(idx, "label", e.target.value)} /></div>
                    <div className="space-y-1"><label className="text-xs">نوع</label>
                      <select className="h-10 w-full rounded-lg border border-border bg-background px-2 text-sm" value={field.type} onChange={(e) => updateField(idx, "type", e.target.value)}>
                        {fieldTypes.map((ft) => <option key={ft.value} value={ft.value}>{ft.label}</option>)}
                      </select>
                    </div>
                    <div className="flex items-end gap-2">
                      <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={field.required} onChange={(e) => updateField(idx, "required", e.target.checked)} /> اجباری</label>
                    </div>
                    <div className="flex items-end"><Button variant="ghost" size="sm" onClick={() => removeField(idx)}><Trash2 className="h-4 w-4 text-red-500" /></Button></div>
                  </div>
                </div>
              ))}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
'''

FORM_SUBMISSIONS = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { formsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, FileText, BarChart3 } from "lucide-react";

export default function FormSubmissionsPage() {
  const { id: factoryId, formId } = useParams();
  const [search, setSearch] = useState("");
  const { data: form } = useQuery({ queryKey: ["form", formId], queryFn: () => formsAPI.detail(formId as string).then((r) => r.data) });
  const { data, isLoading } = useQuery({
    queryKey: ["form-submissions", formId, search],
    queryFn: () => formsAPI.submissions(formId as string, { search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Button variant="ghost" onClick={() => window.history.back()}><ArrowLeft className="h-4 w-4" /></Button>
            <FileText className="h-6 w-6 text-primary" />
            <div><h1 className="text-2xl font-bold">{form?.name}</h1><p className="text-sm text-muted-foreground">ارسال\u200cها</p></div>
          </div>
          <Button variant="outline" onClick={() => window.location.href = "/factory/" + factoryId + "/forms/" + formId + "/analyze"}>
            <BarChart3 className="h-4 w-4" /> تحلیل
          </Button>
        </div>
        <DataTable data={items} loading={isLoading} searchPlaceholder="جستجو در ارسال\u200cها..."
          onSearch={setSearch}
          columns={[
            { key: "id", title: "شناسه", render: (item) => <span className="font-mono text-xs">#{item.id}</span> },
            { key: "submitted_by", title: "ارسال\u200cکننده" },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "created_at", title: "تاریخ", render: (item) => item.created_at ? new Date(item.created_at).toLocaleDateString("fa-IR") : "-" },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

FORM_ANALYZE = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { formsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { AppShell } from "@/components/layout/app-shell";
import { ArrowLeft, FileText, BarChart3, CheckCircle, Clock, XCircle } from "lucide-react";

export default function FormAnalyzePage() {
  const { formId } = useParams();
  const { data: form } = useQuery({ queryKey: ["form", formId], queryFn: () => formsAPI.detail(formId as string).then((r) => r.data) });
  const { data: submissions } = useQuery({ queryKey: ["form-submissions", formId], queryFn: () => formsAPI.submissions(formId as string).then((r) => r.data) });
  const items = Array.isArray(submissions?.data || submissions) ? (submissions?.data || submissions || []) : [];
  const stats = { total: items.length, approved: items.filter((i: any) => i.status === "approved").length, pending: items.filter((i: any) => i.status === "pending").length, rejected: items.filter((i: any) => i.status === "rejected").length };
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center gap-3">
          <button onClick={() => window.history.back()} className="rounded-lg p-1.5 hover:bg-muted"><ArrowLeft className="h-4 w-4" /></button>
          <BarChart3 className="h-6 w-6 text-primary" />
          <h1 className="text-2xl font-bold">تحلیل داده\u200cهای {form?.name}</h1>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricsCard title="کل ارسال\u200cها" value={stats.total} icon={<FileText className="h-5 w-5" />} />
          <MetricsCard title="تایید شده" value={stats.approved} icon={<CheckCircle className="h-5 w-5" />} />
          <MetricsCard title="در انتظار" value={stats.pending} icon={<Clock className="h-5 w-5" />} />
          <MetricsCard title="رد شده" value={stats.rejected} icon={<XCircle className="h-5 w-5" />} />
        </div>
        <Card><CardHeader><CardTitle>تحلیل داده\u200cها</CardTitle></CardHeader>
          <CardContent className="flex items-center justify-center h-48 text-muted-foreground">
            <div className="text-center"><BarChart3 className="h-16 w-16 mx-auto mb-3 opacity-30" /><p>نمودار تحلیل داده\u200cهای فرم</p><p className="text-xs">(پس از فعال\u200cسازی سرویس تحلیل)</p></div>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
'''

DATA_EXPLORER = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { datasetsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { Database, RefreshCw } from "lucide-react";

export default function DataExplorerPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading, refetch } = useQuery({
    queryKey: ["datasets", factoryId, search],
    queryFn: () => datasetsAPI.list({ tenant: factoryId, search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">کاوشگر داده</h1>
          <Button variant="outline" onClick={() => refetch()}><RefreshCw className="h-4 w-4" /></Button>
        </div>
        <DataTable data={items} loading={isLoading} searchPlaceholder="جستجوی دیتاست..."
          onSearch={setSearch}
          columns={[
            { key: "name", title: "نام", render: (item) => <div className="flex items-center gap-2"><Database className="h-4 w-4 text-primary" /><span className="font-medium">{item.name}</span></div> },
            { key: "source_type", title: "نوع منبع" },
            { key: "row_count", title: "ردیف" },
            { key: "last_refreshed", title: "آخرین به\u200cروزرسانی", render: (item) => item.last_refreshed ? new Date(item.last_refreshed).toLocaleDateString("fa-IR") : "-" },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

DATASETS_PAGE = r'''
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
'''

DATA_SOURCES = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { dataSourcesAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Cable } from "lucide-react";

export default function DataSourcesPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["data-sources", factoryId, search],
    queryFn: () => dataSourcesAPI.list({ tenant: factoryId, search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">منابع داده</h1>
        <DataTable data={items} loading={isLoading} searchPlaceholder="جستجوی منبع..."
          onSearch={setSearch}
          columns={[
            { key: "name", title: "نام", render: (item) => <div className="flex items-center gap-2"><Cable className="h-4 w-4 text-muted-foreground" /><span className="font-medium">{item.name}</span></div> },
            { key: "type", title: "نوع" },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

WAREHOUSE_PAGE = r'''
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
'''

QUERIES_PAGE = r'''
"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { useParams } from "next/navigation";
import { datasetsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { Play } from "lucide-react";

export default function QueriesPage() {
  const { id: factoryId } = useParams();
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["saved-queries", factoryId, search],
    queryFn: () => datasetsAPI.list({ tenant: factoryId, search }).then((r) => r.data),
  });
  const items = Array.isArray(data?.data || data) ? (data?.data || data || []) : [];
  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">کوئری\u200cهای ذخیره شده</h1>
        <DataTable data={items} loading={isLoading} searchPlaceholder="جستجوی کوئری..."
          onSearch={setSearch}
          columns={[
            { key: "name", title: "نام", render: (item) => <span className="font-medium">{item.name}</span> },
            { key: "query", title: "کوئری", render: (item) => <code className="text-xs text-muted-foreground">{item.query?.substring(0, 50)}...</code> },
            { key: "actions", title: "عملیات", render: (item) => <Button size="sm" variant="ghost"><Play className="h-3 w-3" /></Button> },
          ]}
        />
      </div>
    </AppShell>
  );
}
'''

# Generate Part 2 pages
pages = [
    ("factory/[id]/tags/[tagId]/page.tsx", TAG_DETAIL),
    ("factory/[id]/tags/[tagId]/analyze/page.tsx", TAG_ANALYZE),
    ("factory/[id]/tags/groups/page.tsx", TAG_GROUPS),
    ("factory/[id]/forms/page.tsx", FORMS_LIST),
    ("factory/[id]/forms/[formId]/builder/page.tsx", FORM_BUILDER),
    ("factory/[id]/forms/[formId]/submissions/page.tsx", FORM_SUBMISSIONS),
    ("factory/[id]/forms/[formId]/analyze/page.tsx", FORM_ANALYZE),
    ("factory/[id]/forms/new/page.tsx", FORM_BUILDER),  # Reuse builder in new mode
    ("factory/[id]/data/page.tsx", DATA_EXPLORER),
    ("factory/[id]/data/datasets/page.tsx", DATASETS_PAGE),
    ("factory/[id]/data/sources/page.tsx", DATA_SOURCES),
    ("factory/[id]/data/warehouse/page.tsx", WAREHOUSE_PAGE),
    ("factory/[id]/data/queries/page.tsx", QUERIES_PAGE),
]

n = 0
for path, content in pages:
    w(path, content)
    n += 1
print(f"\n=== Part 2 done: {n} pages ===")
