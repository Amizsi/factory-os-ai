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
