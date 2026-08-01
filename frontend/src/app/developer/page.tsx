"use client";
import { useState } from "react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Tabs } from "@/components/ui/tabs";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Badge, StatusBadge } from "@/components/ui/badge";
import { PermissionGate } from "@/components/layout/permission-gate";
import { Breadcrumb } from "@/components/ui/breadcrumb";
import { Separator } from "@/components/ui/separator";
import { cn } from "@/lib/utils";
import { Code2, Webhook, Shield, Flag, Settings2, Database, ScrollText, Terminal, Send, Copy, CheckCircle, XCircle, RefreshCw } from "lucide-react";
import toast from "react-hot-toast";

export default function DeveloperPage() {
  const [tab, setTab] = useState("api");

  return (
    <PermissionGate permission="superuser" showError>
      <AppShell>
        <div className="space-y-6 p-4 lg:p-6 max-w-6xl mx-auto">
          <div>
            <Breadcrumb items={[{ label: "توسعه‌دهندگان" }]} />
            <h1 className="text-2xl font-bold mt-2">مرکز توسعه‌دهندگان</h1>
            <p className="text-sm text-muted-foreground">ابزارهای توسعه، تست و عیب‌یابی</p>
          </div>

          <Tabs
            tabs={[
              { id: "api", label: "API Explorer", icon: <Code2 className="h-4 w-4" /> },
              { id: "webhook", label: "Webhook Tester", icon: <Webhook className="h-4 w-4" /> },
              { id: "permissions", label: "Permission Inspector", icon: <Shield className="h-4 w-4" /> },
              { id: "features", label: "Feature Inspector", icon: <Flag className="h-4 w-4" /> },
              { id: "config", label: "Configuration", icon: <Settings2 className="h-4 w-4" /> },
              { id: "logs", label: "Log Explorer", icon: <ScrollText className="h-4 w-4" /> },
            ]}
            activeTab={tab}
            onChange={setTab}
          />

          {tab === "api" && <ApiExplorer />}
          {tab === "webhook" && <WebhookTester />}
          {tab === "permissions" && <PermissionInspector />}
          {tab === "features" && <FeatureInspector />}
          {tab === "config" && <ConfigViewer />}
          {tab === "logs" && <LogExplorer />}
        </div>
      </AppShell>
    </PermissionGate>
  );
}

function ApiExplorer() {
  const [method, setMethod] = useState("GET");
  const [endpoint, setEndpoint] = useState("/api/v1/");
  const [response, setResponse] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const endpoints = [
    { method: "GET", path: "/api/v1/tenants/", desc: "لیست کارخانه‌ها" },
    { method: "POST", path: "/api/v1/tenants/", desc: "ایجاد کارخانه" },
    { method: "GET", path: "/api/v1/users/", desc: "لیست کاربران" },
    { method: "GET", path: "/api/v1/roles/", desc: "لیست نقش‌ها" },
    { method: "GET", path: "/api/v1/licenses/", desc: "لیست لایسنس‌ها" },
    { method: "GET", path: "/api/v1/analyses/", desc: "تحلیل‌ها" },
  ];

  const handleSend = async () => {
    setLoading(true);
    await new Promise((r) => setTimeout(r, 800));
    setResponse({
      status: 200,
      time: "۲۳۴ms",
      body: { success: true, message: "API Explorer - Dev Mode", data: [] },
      headers: { "content-type": "application/json", "x-request-id": `req_${Date.now()}` },
    });
    setLoading(false);
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
      <div className="lg:col-span-2 space-y-4">
        <Card>
          <CardHeader><CardTitle>Request</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-2">
              <Select
                value={method}
                onChange={(e) => setMethod(e.target.value)}
                options={[
                  { value: "GET", label: "GET" },
                  { value: "POST", label: "POST" },
                  { value: "PUT", label: "PUT" },
                  { value: "PATCH", label: "PATCH" },
                  { value: "DELETE", label: "DELETE" },
                ]}
                className="w-24"
              />
              <Input value={endpoint} onChange={(e) => setEndpoint(e.target.value)} className="flex-1 font-mono text-sm" />
              <Button onClick={handleSend} loading={loading} icon={<Send className="h-4 w-4" />}>
                Send
              </Button>
            </div>
          </CardContent>
        </Card>
        {response && (
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle>Response</CardTitle>
                <div className="flex items-center gap-2 text-sm">
                  <StatusBadge status="active" />
                  <span className="text-muted-foreground">{response.time}</span>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <pre className="rounded-lg bg-muted p-4 text-sm font-mono overflow-auto max-h-64">
                {JSON.stringify(response.body, null, 2)}
              </pre>
            </CardContent>
          </Card>
        )}
      </div>
      <Card>
        <CardHeader><CardTitle>Endpoints</CardTitle></CardHeader>
        <CardContent className="space-y-1">
          {endpoints.map((ep) => (
            <button
              key={ep.path}
              onClick={() => { setMethod(ep.method); setEndpoint(ep.path); }}
              className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm hover:bg-muted transition-colors text-right"
            >
              <Badge variant={ep.method === "GET" ? "success" : ep.method === "POST" ? "info" : "warning"} size="sm">
                {ep.method}
              </Badge>
              <span className="font-mono text-xs truncate flex-1">{ep.path}</span>
            </button>
          ))}
        </CardContent>
      </Card>
    </div>
  );
}

function WebhookTester() {
  const [url, setUrl] = useState("");
  const [payload, setPayload] = useState('{\n  "event": "test",\n  "data": {}\n}');
  const [logs, setLogs] = useState<{ time: string; status: string; url: string }[]>([]);

  const handleSend = () => {
    const entry = { time: new Date().toLocaleString("fa-IR"), status: "200", url };
    setLogs([entry, ...logs]);
    toast.success("Webhook sent successfully (dev mode)");
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
      <Card>
        <CardHeader><CardTitle>Send Webhook</CardTitle></CardHeader>
        <CardContent className="space-y-4">
          <Input label="Webhook URL" placeholder="https://hooks.example.com/endpoint" value={url} onChange={(e) => setUrl(e.target.value)} dir="ltr" />
          <div className="space-y-1.5">
            <label className="text-sm font-medium text-foreground">Payload</label>
            <textarea
              className="w-full min-h-[200px] rounded-lg border border-border bg-background p-3 font-mono text-sm focus:outline-none focus:ring-2 focus:ring-primary/20"
              value={payload}
              onChange={(e) => setPayload(e.target.value)}
            />
          </div>
          <Button onClick={handleSend} disabled={!url} icon={<Send className="h-4 w-4" />}>
            Send Webhook
          </Button>
        </CardContent>
      </Card>
      <Card>
        <CardHeader>
          <CardTitle>Webhook Logs</CardTitle>
          <CardDescription>{logs.length} requests sent</CardDescription>
        </CardHeader>
        <CardContent>
          {logs.length === 0 ? (
            <p className="text-sm text-muted-foreground text-center py-8">No webhooks sent yet</p>
          ) : (
            <div className="space-y-2">
              {logs.map((log, i) => (
                <div key={i} className="flex items-center justify-between rounded-lg border border-border p-3">
                  <div className="flex items-center gap-2">
                    <CheckCircle className="h-4 w-4 text-green-500" />
                    <span className="text-sm font-mono truncate max-w-[200px]">{log.url}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge variant="success" size="sm">{log.status}</Badge>
                    <span className="text-xs text-muted-foreground">{log.time}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

function PermissionInspector() {
  const roles = [
    { role: "superadmin", perms: "Full Access", icon: "Shield" },
    { role: "factory_admin", perms: "۱۸۹ مجوز", icon: "Users" },
    { role: "manager", perms: "۱۲۴ مجوز", icon: "User" },
    { role: "supervisor", perms: "۶۷ مجوز", icon: "User" },
    { role: "operator", perms: "۲۳ مجوز", icon: "User" },
  ];

  return (
    <Card>
      <CardHeader><CardTitle>Permission Inspector</CardTitle></CardHeader>
      <CardContent>
        <div className="space-y-3">
          {roles.map((r) => (
            <div key={r.role} className="flex items-center justify-between rounded-lg border border-border p-4">
              <div className="flex items-center gap-3">
                <Shield className="h-5 w-5 text-muted-foreground" />
                <div>
                  <p className="text-sm font-medium">{r.role}</p>
                  <p className="text-xs text-muted-foreground">{r.perms}</p>
                </div>
              </div>
              <Button size="sm" variant="outline">Inspect</Button>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}

function FeatureInspector() {
  const features = [
    { name: "هوش مصنوعی", key: "ai", status: "active", module: "ai" },
    { name: "تحلیل پیشرفته", key: "advanced_analytics", status: "active", module: "analytics" },
    { name: "پیش‌بینی", key: "predictions", status: "active", module: "ai" },
    { name: "SSO", key: "sso", status: "inactive", module: "security" },
    { name: "LDAP", key: "ldap", status: "inactive", module: "security" },
    { name: "Webhook", key: "webhooks", status: "active", module: "core" },
    { name: "API Access", key: "api", status: "active", module: "core" },
    { name: "MFA", key: "mfa", status: "active", module: "security" },
  ];

  return (
    <Card>
      <CardHeader><CardTitle>Feature Flags — فعال و غیرفعال</CardTitle></CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {features.map((f) => (
            <div key={f.key} className="flex items-center justify-between rounded-lg border border-border p-3">
              <div className="flex items-center gap-2">
                {f.status === "active" ? <CheckCircle className="h-4 w-4 text-green-500" /> : <XCircle className="h-4 w-4 text-red-500" />}
                <div>
                  <p className="text-sm font-medium">{f.name}</p>
                  <p className="text-[10px] text-muted-foreground font-mono">{f.key}</p>
                </div>
              </div>
              <Badge variant={f.status === "active" ? "success" : "secondary"} size="sm">{f.status}</Badge>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}

function ConfigViewer() {
  const configs = [
    { key: "NEXT_PUBLIC_API_URL", value: "http://localhost:8000", type: "env" },
    { key: "NEXT_PUBLIC_WS_URL", value: "ws://localhost:8000/ws", type: "env" },
    { key: "MAX_LOGIN_ATTEMPTS", value: "5", type: "system" },
    { key: "SESSION_TIMEOUT", value: "30 min", type: "system" },
    { key: "MFA_ENABLED", value: "true", type: "feature" },
    { key: "UPLOAD_MAX_SIZE", value: "50 MB", type: "system" },
    { key: "CACHE_TTL", value: "300s", type: "system" },
    { key: "RATE_LIMIT", value: "100/min", type: "security" },
  ];

  return (
    <Card>
      <CardHeader><CardTitle>System Configuration</CardTitle></CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
          {configs.map((c) => (
            <div key={c.key} className="flex items-center justify-between rounded-lg border border-border p-3">
              <div>
                <p className="text-sm font-mono text-xs">{c.key}</p>
                <p className="text-xs text-muted-foreground">{c.value}</p>
              </div>
              <Badge variant="secondary" size="sm">{c.type}</Badge>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}

function LogExplorer() {
  const [logLevel, setLogLevel] = useState("all");
  const [logs] = useState([
    { time: "۱۴:۲۳:۴۵", level: "info", message: "User logged in: admin@factoryos.com", source: "auth" },
    { time: "۱۴:۲۳:۴۶", level: "info", message: "Session created: sess_abc123", source: "session" },
    { time: "۱۴:۲۴:۰۱", level: "warn", message: "Rate limit approaching: 85/100 req/min", source: "api" },
    { time: "۱۴:۲۴:۱۵", level: "error", message: "Database connection timeout", source: "db", detail: "Connection pool exhausted" },
    { time: "۱۴:۲۴:۲۰", level: "info", message: "License verified: enterprise (365 days remaining)", source: "license" },
    { time: "۱۴:۲۵:۰۰", level: "info", message: "Backup completed: 2.4GB", source: "backup" },
    { time: "۱۴:۲۵:۳۰", level: "warn", message: "Disk usage at 78%", source: "system" },
    { time: "۱۴:۲۶:۰۰", level: "info", message: "Webhook triggered: export-report", source: "webhook" },
  ]);

  const levelColors: Record<string, string> = {
    info: "text-blue-500 bg-blue-50 dark:bg-blue-900/20",
    warn: "text-amber-500 bg-amber-50 dark:bg-amber-900/20",
    error: "text-red-500 bg-red-50 dark:bg-red-900/20",
  };

  const filtered = logLevel === "all" ? logs : logs.filter((l) => l.level === logLevel);

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle>Log Explorer</CardTitle>
          <div className="flex items-center gap-2">
            <Select
              value={logLevel}
              onChange={(e) => setLogLevel(e.target.value)}
              options={[
                { value: "all", label: "All Levels" },
                { value: "info", label: "Info" },
                { value: "warn", label: "Warning" },
                { value: "error", label: "Error" },
              ]}
              className="w-32"
            />
            <Button variant="outline" size="sm" icon={<RefreshCw className="h-4 w-4" />}>Refresh</Button>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <div className="space-y-1 max-h-[500px] overflow-y-auto">
          {filtered.map((log, i) => (
            <div key={i} className="flex items-start gap-3 rounded-lg p-2 hover:bg-muted/50 font-mono text-xs">
              <span className="text-muted-foreground w-16 shrink-0">{log.time}</span>
              <span className={cn("w-12 shrink-0 font-medium", levelColors[log.level]?.split(" ")[0])}>
                {log.level.toUpperCase()}
              </span>
              <span className="flex-1">{log.message}</span>
              <span className="text-muted-foreground w-16 text-left">{log.source}</span>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
