"use client";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { providerAPI } from "@/lib/api";
import { Server, ArrowLeft, Save } from "lucide-react";

const PROVIDER_TYPES = [
  { value: "openai", label: "OpenAI" }, { value: "claude", label: "Anthropic Claude" },
  { value: "gemini", label: "Google Gemini" }, { value: "deepseek", label: "DeepSeek" },
  { value: "ollama", label: "Ollama" }, { value: "azure_openai", label: "Azure OpenAI" },
  { value: "openrouter", label: "OpenRouter" }, { value: "groq", label: "Groq" },
  { value: "huggingface", label: "HuggingFace" }, { value: "local", label: "Local / Private" },
];

export default function NewProviderPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const [form, setForm] = useState<any>({ provider_type: "openai", priority: 1, retry_count: 3, is_active: true });

  const save = async () => {
    try {
      await providerAPI.create(form);
      router.back();
    } catch {}
  };

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center gap-3">
          <span className="cursor-pointer" onClick={() => router.back()}><ArrowLeft className="h-5 w-5" /></span>
          <Server className="h-6 w-6 text-blue-500" /><h1 className="text-2xl font-bold">ارائه‌دهنده جدید</h1>
        </div>
        <Card>
          <CardContent className="space-y-4 pt-6">
            <div className="grid grid-cols-2 gap-4">
              <div><label className="text-sm font-medium">نام</label><input className="w-full p-2 border rounded-lg bg-background mt-1" value={form.name || ""} onChange={e => setForm({...form, name: e.target.value})} /></div>
              <div><label className="text-sm font-medium">نوع</label>
                <select className="w-full p-2 border rounded-lg bg-background mt-1" value={form.provider_type} onChange={e => setForm({...form, provider_type: e.target.value})}>
                  {PROVIDER_TYPES.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
                </select>
              </div>
              <div className="col-span-2"><label className="text-sm font-medium">Base URL</label><input className="w-full p-2 border rounded-lg bg-background mt-1" value={form.base_url || ""} onChange={e => setForm({...form, base_url: e.target.value})} /></div>
              <div className="col-span-2"><label className="text-sm font-medium">API Key</label><input type="password" className="w-full p-2 border rounded-lg bg-background mt-1" value={form.api_key || ""} onChange={e => setForm({...form, api_key_encrypted: e.target.value})} /></div>
              <div><label className="text-sm font-medium">مدل پیش‌فرض</label><input className="w-full p-2 border rounded-lg bg-background mt-1" value={form.default_model || ""} onChange={e => setForm({...form, default_model: e.target.value})} /></div>
              <div><label className="text-sm font-medium">اولویت</label><input type="number" className="w-full p-2 border rounded-lg bg-background mt-1" value={form.priority} onChange={e => setForm({...form, priority: parseInt(e.target.value)})} /></div>
            </div>
            <Button onClick={save}><Save className="h-4 w-4 ml-1" /> ذخیره</Button>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
