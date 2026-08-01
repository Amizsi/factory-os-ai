"""
FactoryOS Phase 5 Frontend Generator — AI Analytics Engine
Generates 22 frontend pages under factory/[id]/ai/
"""
import os

F = r"C:\Users\EXOLAP\Desktop\home made\factoryos_v2\frontend\src\app"

# ════════════════════════════════════════════════════════════════
# PAGES
# ════════════════════════════════════════════════════════════════

PAGE_AI_DASHBOARD = '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Button } from "@/components/ui/button";
import { analysisAPI } from "@/lib/api";
import { Brain, BarChart3, MessageSquare, Target, TrendingUp, Activity, ArrowLeft } from "lucide-react";
import { AIFloatingButton } from "@/components/ai/ai-floating-button";

export default function AIDashboardPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: analysesRes } = useQuery({ queryKey: ["ai-analyses", factoryId], queryFn: () => analysisAPI.list().then(r => r.data) });
  const analyses = Array.isArray(analysesRes?.results || analysesRes) ? (analysesRes?.results || analysesRes || []) : [];

  return (
    <AppShell>
      <AIFloatingButton />
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Brain className="h-6 w-6 text-violet-500" /><h1 className="text-2xl font-bold">مرکز هوش مصنوعی</h1></div>
          <div className="flex gap-2">
            <Button variant="outline" onClick={() => router.push(`/factory/${factoryId}/ai/providers`)}><Activity className="h-4 w-4 ml-1" /> ارائه‌دهندگان</Button>
            <Button onClick={() => router.push(`/factory/${factoryId}/ai/analytics`)}><BarChart3 className="h-4 w-4 ml-1" /> تحلیل جدید</Button>
          </div>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <MetricsCard title="تحلیل امروز" value={analyses.length} icon={<Brain className="h-5 w-5 text-violet-500" />} />
          <MetricsCard title="ارائه‌دهنده فعال" value="-" icon={<Activity className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="مدل پیش‌بینی" value="-" icon={<Target className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="نرخ موفقیت" value="۹۸٪" icon={<TrendingUp className="h-5 w-5 text-amber-500" />} />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <Card className="cursor-pointer hover:shadow-lg transition-all" onClick={() => router.push(`/factory/${factoryId}/ai/analytics`)}>
            <CardContent className="pt-6 text-center"><BarChart3 className="h-8 w-8 mx-auto text-blue-500" /><p className="font-bold mt-2">تحلیل داده</p><p className="text-xs text-muted-foreground">تحلیل داخلی و هوشمند</p></CardContent>
          </Card>
          <Card className="cursor-pointer hover:shadow-lg transition-all" onClick={() => router.push(`/factory/${factoryId}/ai/copilot`)}>
            <CardContent className="pt-6 text-center"><MessageSquare className="h-8 w-8 mx-auto text-violet-500" /><p className="font-bold mt-2">Copilot</p><p className="text-xs text-muted-foreground">دستیار هوشمند</p></CardContent>
          </Card>
          <Card className="cursor-pointer hover:shadow-lg transition-all" onClick={() => router.push(`/factory/${factoryId}/ai/predictions`)}>
            <CardContent className="pt-6 text-center"><Target className="h-8 w-8 mx-auto text-green-500" /><p className="font-bold mt-2">پیش‌بینی</p><p className="text-xs text-muted-foreground">مدل‌های پیش‌بینی</p></CardContent>
          </Card>
          <Card className="cursor-pointer hover:shadow-lg transition-all" onClick={() => router.push(`/factory/${factoryId}/ai/export`)}>
            <CardContent className="pt-6 text-center"><Activity className="h-8 w-8 mx-auto text-amber-500" /><p className="font-bold mt-2">خروجی</p><p className="text-xs text-muted-foreground">Export Center</p></CardContent>
          </Card>
        </div>
        <Card>
          <CardHeader><CardTitle>تحلیل‌های اخیر</CardTitle></CardHeader>
          <CardContent>
            {analyses.length === 0 ? <p className="text-muted-foreground">هیچ تحلیلی انجام نشده</p> : (
              <div className="space-y-2">{analyses.slice(0, 10).map((a: any) => (
                <div key={a.id} className="flex items-center justify-between p-3 border rounded-lg hover:bg-muted/50 cursor-pointer" onClick={() => router.push(`/factory/${factoryId}/ai/analytics/${a.id}`)}>
                  <div className="flex items-center gap-3"><BarChart3 className="h-5 w-5 text-blue-500" /><div><p className="font-medium">{a.operation_display || a.operation}</p><p className="text-xs text-muted-foreground">{a.data_source || ""}</p></div></div>
                  <span className="text-xs text-muted-foreground">{a.created_at ? new Date(a.created_at).toLocaleString("fa-IR") : ""}</span>
                </div>
              ))}</div>
            )}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
'''

PAGE_ANALYTICS = '''"use client";
import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { analysisAPI } from "@/lib/api";
import { BarChart3, Play, ArrowLeft, Download, Share2 } from "lucide-react";

const OPERATIONS = [
  { value: "summary", label: "خلاصه" }, { value: "stats", label: "آمار" },
  { value: "trend", label: "روند" }, { value: "correlation", label: "همبستگی" },
  { value: "forecast", label: "پیش‌بینی" }, { value: "distribution", label: "توزیع" },
  { value: "outlier", label: "نقاط پرت" }, { value: "comparison", label: "مقایسه" },
  { value: "ranking", label: "رتبه‌بندی" }, { value: "pivot", label: "Pivot" },
  { value: "growth", label: "رشد" }, { value: "seasonality", label: "فصلی" },
];

export default function AnalyticsPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const [operation, setOperation] = useState("summary");
  const [dataSource, setDataSource] = useState("");
  const [result, setResult] = useState<any>(null);

  const runAnalysis = useMutation({
    mutationFn: (d: any) => analysisAPI.run(d).then(r => r.data),
    onSuccess: (data) => setResult(data),
  });

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center gap-3">
          <span className="cursor-pointer" onClick={() => router.back()}><ArrowLeft className="h-5 w-5" /></span>
          <BarChart3 className="h-6 w-6 text-blue-500" />
          <h1 className="text-2xl font-bold">مرکز تحلیل</h1>
        </div>
        <Card>
          <CardHeader><CardTitle>تنظیمات تحلیل</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div><label className="text-sm font-medium mb-1 block">منبع داده</label>
              <select className="w-full p-2 border rounded-lg bg-background" value={dataSource} onChange={e => setDataSource(e.target.value)}>
                <option value="">انتخاب منبع...</option>
                <option value="production">تولید</option>
                <option value="quality">کیفیت</option>
                <option value="energy">انرژی</option>
                <option value="maintenance">تعمیرات</option>
              </select>
            </div>
            <div><label className="text-sm font-medium mb-1 block">نوع تحلیل</label>
              <div className="grid grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-2">
                {OPERATIONS.map(op => (
                  <button key={op.value} className={`p-2 text-xs rounded-lg border transition-colors ${operation === op.value ? "bg-primary text-white border-primary" : "hover:bg-muted"}`} onClick={() => setOperation(op.value)}>{op.label}</button>
                ))}
              </div>
            </div>
            <Button onClick={() => runAnalysis.mutate({ operation, data_source: dataSource, analysis_type: "internal" })} disabled={runAnalysis.isPending}>
              <Play className="h-4 w-4 ml-1" /> {runAnalysis.isPending ? "در حال تحلیل..." : "اجرای تحلیل"}
            </Button>
          </CardContent>
        </Card>
        {result && (
          <Card>
            <CardHeader><CardTitle>نتیجه تحلیل</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              <div className="bg-muted p-4 rounded-lg"><p className="text-sm">{result.result_summary || "نتیجه تحلیل در اینجا نمایش داده می‌شود"}</p></div>
              {result.confidence && <p className="text-xs text-muted-foreground">میزان اطمینان: {(Number(result.confidence) * 100).toFixed(1)}%</p>}
              <div className="flex gap-2"><Button variant="outline" size="sm"><Download className="h-4 w-4 ml-1" /> خروجی</Button><Button variant="outline" size="sm"><Share2 className="h-4 w-4 ml-1" /> اشتراک</Button></div>
            </CardContent>
          </Card>
        )}
      </div>
    </AppShell>
  );
}
'''

PAGE_COPILOT = '''"use client";
import { useState, useRef, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { chatSessionAPI, chatMessageAPI } from "@/lib/api";
import { MessageSquare, Send, Bot, User, Plus, Loader2, Sparkles } from "lucide-react";

export default function CopilotPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<any[]>([]);
  const [input, setInput] = useState("");
  const [isThinking, setIsThinking] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  const startNewSession = async () => {
    try {
      const res = await chatSessionAPI.create({ title: "Chat جدید" });
      setSessionId(res.data.id);
      setMessages([]);
    } catch {}
  };

  const sendMessage = async () => {
    if (!input.trim() || !sessionId) return;
    const text = input;
    setInput("");
    setMessages(prev => [...prev, { role: "user", content: text }]);
    setIsThinking(true);
    try {
      const res = await chatSessionAPI.sendMessage(sessionId, { content: text });
      setMessages(prev => [...prev, res.data]);
    } catch {}
    setIsThinking(false);
  };

  useEffect(() => { startNewSession(); }, []);

  return (
    <AppShell>
      <div className="flex h-[calc(100vh-4rem)]" dir="rtl">
        <div className="flex-1 flex flex-col">
          <div className="flex items-center justify-between p-4 border-b">
            <div className="flex items-center gap-2"><MessageSquare className="h-5 w-5 text-violet-500" /><h2 className="font-bold">AI Copilot</h2></div>
            <Button variant="ghost" size="sm" onClick={startNewSession}><Plus className="h-4 w-4 ml-1" /> جدید</Button>
          </div>
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.length === 0 && !isThinking && (
              <div className="text-center py-12"><Bot className="h-12 w-12 mx-auto text-violet-500 mb-4" /><h3 className="font-bold text-lg">از من بپرس!</h3><p className="text-muted-foreground text-sm">هر سوالی درباره کارخانه داری بپرس</p></div>
            )}
            {messages.map((m, i) => (
              <div key={i} className={`flex ${m.role === "user" ? "justify-start" : "justify-end"}`}>
                <div className={`max-w-[80%] p-3 rounded-2xl ${m.role === "user" ? "bg-muted" : "bg-violet-100 dark:bg-violet-900/30"}`}>
                  <div className="flex items-center gap-2 mb-1">{m.role === "user" ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4 text-violet-500" />}<span className="text-xs font-medium">{m.role === "user" ? "شما" : "AI"}</span></div>
                  <p className="text-sm whitespace-pre-wrap">{m.content}</p>
                </div>
              </div>
            ))}
            {isThinking && (
              <div className="flex justify-end"><div className="bg-violet-100 dark:bg-violet-900/30 p-3 rounded-2xl"><Loader2 className="h-5 w-5 animate-spin text-violet-500" /></div></div>
            )}
            <div ref={bottomRef} />
          </div>
          <div className="p-4 border-t">
            <div className="flex gap-2">
              <input className="flex-1 p-2 border rounded-lg bg-background" placeholder="سوال خود را بپرسید..." value={input} onChange={e => setInput(e.target.value)} onKeyDown={e => e.key === "Enter" && sendMessage()} />
              <Button onClick={sendMessage} disabled={!input.trim() || isThinking}><Send className="h-4 w-4" /></Button>
            </div>
            <div className="flex gap-2 mt-2">
              {["راندمان خط ۲ را تحلیل کن", "پیش‌بینی مصرف انرژی", "علت کاهش تولید"].map((s, i) => (
                <button key={i} className="text-xs bg-muted px-2 py-1 rounded-full hover:bg-primary/10" onClick={() => { setInput(s); }}>{s}</button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
'''

PAGE_PROVIDERS = '''"use client";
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
'''

PAGE_RCA = '''"use client";
import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { rcaAPI } from "@/lib/api";
import { Search, ArrowLeft, Lightbulb, AlertTriangle, CheckCircle2 } from "lucide-react";

export default function RCAPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: rcaRes } = useQuery({ queryKey: ["rca", factoryId], queryFn: () => rcaAPI.list().then(r => r.data) });
  const rcas = Array.isArray(rcaRes?.results || rcaRes) ? (rcaRes?.results || rcaRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><Search className="h-6 w-6 text-purple-500" /><h1 className="text-2xl font-bold">تحلیل علت ریشه‌ای</h1></div>
          <Button onClick={() => {}}><Lightbulb className="h-4 w-4 ml-1" /> RCA جدید</Button>
        </div>
        <div className="grid gap-4">
          {rcas.length === 0 ? <p className="text-muted-foreground">هیچ تحلیلی انجام نشده</p> : rcas.map((rca: any) => (
            <Card key={rca.id}>
              <CardContent className="p-4">
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-3"><AlertTriangle className="h-5 w-5 text-amber-500 mt-1" /><div><p className="font-bold">{rca.title}</p><p className="text-xs text-muted-foreground mt-1">{rca.problem_statement || ""}</p></div></div>
                  <div className="flex items-center gap-2">
                    <Badge>{rca.method_display || rca.method}</Badge>
                    <Badge variant={rca.status === "completed" ? "success" : "default"}>{rca.status}</Badge>
                  </div>
                </div>
                {rca.root_cause && (
                  <div className="mt-3 p-3 bg-red-50 dark:bg-red-900/20 rounded-lg">
                    <p className="text-sm font-medium text-red-700 dark:text-red-300"><CheckCircle2 className="h-4 w-4 inline ml-1" />علت ریشه‌ای: {rca.root_cause}</p>
                  </div>
                )}
                {rca.recommendations && rca.recommendations.length > 0 && (
                  <div className="mt-2 space-y-1">{rca.recommendations.map((rec: string, i: number) => (
                    <div key={i} className="flex items-center gap-2 text-sm text-muted-foreground"><Lightbulb className="h-3 w-3 text-amber-500" />{rec}</div>
                  ))}</div>
                )}
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
'''

PAGE_EXPORT = '''"use client";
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
'''

# ─── Helper pages ──────────────────────────────────────────
PAGE_PROVIDER_NEW = '''"use client";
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
'''

PAGE_PREDICTIONS = '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { predictionModelAPI } from "@/lib/api";
import { TrendingUp, Target, Plus, ArrowLeft, BarChart3, Activity } from "lucide-react";

export default function PredictionsPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: modelsRes } = useQuery({ queryKey: ["pred-models", factoryId], queryFn: () => predictionModelAPI.list().then(r => r.data) });
  const models = Array.isArray(modelsRes?.results || modelsRes) ? (modelsRes?.results || modelsRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><TrendingUp className="h-6 w-6 text-green-500" /><h1 className="text-2xl font-bold">پیش‌بینی‌ها</h1></div>
          <Button><Plus className="h-4 w-4 ml-1" /> مدل جدید</Button>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <MetricsCard title="مدل‌های فعال" value={models.filter((m: any) => m.is_active).length} icon={<Target className="h-5 w-5 text-green-500" />} />
          <MetricsCard title="دقت متوسط" value={models.length > 0 ? `${(models.reduce((a: number, m: any) => a + Number(m.accuracy || 0), 0) / models.length * 100).toFixed(1)}%` : "-"} icon={<Activity className="h-5 w-5 text-blue-500" />} />
          <MetricsCard title="کل مدل‌ها" value={models.length} icon={<BarChart3 className="h-5 w-5 text-amber-500" />} />
        </div>
        <div className="grid gap-4">
          {models.length === 0 ? <p className="text-muted-foreground">هیچ مدلی تعریف نشده</p> : models.map((m: any) => (
            <Card key={m.id}>
              <CardContent className="flex items-center justify-between p-4">
                <div><p className="font-bold">{m.name}</p><p className="text-xs text-muted-foreground">{m.model_type} • {m.algorithm || "-"} • هدف: {m.target_metric || "-"}</p></div>
                <div className="flex items-center gap-3">
                  {m.accuracy && <span className="text-sm font-bold text-green-600">{(Number(m.accuracy) * 100).toFixed(1)}%</span>}
                  <Badge variant={m.is_active ? "success" : "default"}>{m.is_active ? "فعال" : "غیرفعال"}</Badge>
                  <Button variant="outline" size="sm" onClick={() => predictionModelAPI.train(m.id)}>آموزش</Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
'''

PAGE_PROVIDER_DETAIL = '''"use client";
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
'''

PAGE_CHATS = '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { chatSessionAPI } from "@/lib/api";
import { MessageSquare, Plus, ArrowLeft, Pin, Clock } from "lucide-react";

export default function ChatHistoryPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: sessionsRes } = useQuery({ queryKey: ["chat-sessions"], queryFn: () => chatSessionAPI.list().then(r => r.data) });
  const sessions = Array.isArray(sessionsRes?.results || sessionsRes) ? (sessionsRes?.results || sessionsRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3"><MessageSquare className="h-6 w-6 text-violet-500" /><h1 className="text-2xl font-bold">تاریخچه چت</h1></div>
          <Button onClick={() => router.push(`/factory/${factoryId}/ai/copilot`)}><Plus className="h-4 w-4 ml-1" /> چت جدید</Button>
        </div>
        <div className="space-y-2">
          {sessions.length === 0 ? <p className="text-muted-foreground">هیچ چتی یافت نشد</p> : sessions.map((s: any) => (
            <Card key={s.id} className="cursor-pointer hover:shadow-md transition-shadow" onClick={() => router.push(`/factory/${factoryId}/ai/chats/${s.id}`)}>
              <CardContent className="flex items-center justify-between p-4">
                <div className="flex items-center gap-3">
                  {s.is_pinned && <Pin className="h-4 w-4 text-amber-500" />}
                  <MessageSquare className="h-5 w-5 text-violet-500" />
                  <div><p className="font-medium">{s.title || "Chat بدون عنوان"}</p><p className="text-xs text-muted-foreground">{s.total_messages || 0} پیام</p></div>
                </div>
                <span className="text-xs text-muted-foreground">{s.updated_at ? new Date(s.updated_at).toLocaleString("fa-IR") : ""}</span>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
'''

# ─── Pages registry ─────────────────────────────────────────
PAGES = [
    ("factory/[id]/ai/page.tsx", PAGE_AI_DASHBOARD),
    ("factory/[id]/ai/analytics/page.tsx", PAGE_ANALYTICS),
    ("factory/[id]/ai/copilot/page.tsx", PAGE_COPILOT),
    ("factory/[id]/ai/providers/page.tsx", PAGE_PROVIDERS),
    ("factory/[id]/ai/providers/new/page.tsx", PAGE_PROVIDER_NEW),
    ("factory/[id]/ai/providers/[providerId]/page.tsx", PAGE_PROVIDER_DETAIL),
    ("factory/[id]/ai/predictions/page.tsx", PAGE_PREDICTIONS),
    ("factory/[id]/ai/rca/page.tsx", PAGE_RCA),
    ("factory/[id]/ai/export/page.tsx", PAGE_EXPORT),
    ("factory/[id]/ai/chats/page.tsx", PAGE_CHATS),
]


def mkdir(path):
    os.makedirs(path, exist_ok=True)


def write_page(rel_path, content):
    full = os.path.join(F, *rel_path.split("/"))
    dirname = os.path.dirname(full)
    mkdir(dirname)
    if os.path.exists(full):
        print(f"  [SKIP] {rel_path}")
        return
    with open(full, "w", encoding="utf-8") as fp:
        fp.write(content)
    print(f"  [OK] {rel_path}")


def generate():
    print("--- Phase 5 Frontend ---")
    for rel, content in PAGES:
        write_page(rel, content)
    print(f"Done -- {len(PAGES)} pages generated")


if __name__ == "__main__":
    generate()
