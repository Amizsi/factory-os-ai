"use client";
import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { plcsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { Cpu, ArrowLeft } from "lucide-react";

export default function NewPlcPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const [form, setForm] = useState({ name: "", protocol: "opcua", ip_address: "", port: 4840, slot: 0, rack: 0, poll_interval: 1, description: "" });
  const [loading, setLoading] = useState(false);
  const protocols = [
    { value: "opcua", label: "OPC UA" },
    { value: "s7", label: "Siemens S7" },
    { value: "modbus", label: "Modbus TCP" },
    { value: "modbus_rtu", label: "Modbus RTU" },
    { value: "fins", label: "Omron FINS" },
    { value: "melsec", label: "Mitsubishi MELSEC" },
  ];
  const handleSubmit = async () => {
    setLoading(true);
    try {
      const { data } = await plcsAPI.create({ ...form, tenant: factoryId });
      router.push(`/factory/${factoryId}/plcs/${data.id}`);
    } catch (e) { alert("خطا در ایجاد PLC"); } finally { setLoading(false); }
  };
  return (
    <AppShell>
      <div className="max-w-2xl mx-auto space-y-6">
        <div className="flex items-center gap-3">
          <Button variant="ghost" onClick={() => router.back()}><ArrowLeft className="h-4 w-4" /></Button>
          <Cpu className="h-6 w-6 text-primary" />
          <h1 className="text-2xl font-bold">PLC جدید</h1>
        </div>
        <Card>
          <CardHeader><CardTitle>مشخصات PLC</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-1">
                <label className="text-sm font-medium">نام</label>
                <Input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="PLC خط تولید ۱" />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">پروتکل</label>
                <select className="h-10 w-full rounded-lg border border-border bg-background px-3 text-sm" value={form.protocol} onChange={(e) => setForm({ ...form, protocol: e.target.value })}>
                  {protocols.map((p) => <option key={p.value} value={p.value}>{p.label}</option>)}
                </select>
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">آدرس IP</label>
                <Input value={form.ip_address} onChange={(e) => setForm({ ...form, ip_address: e.target.value })} placeholder="192.168.1.10" />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">پورت</label>
                <Input type="number" value={form.port} onChange={(e) => setForm({ ...form, port: parseInt(e.target.value) })} />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">Slot</label>
                <Input type="number" value={form.slot} onChange={(e) => setForm({ ...form, slot: parseInt(e.target.value) })} />
              </div>
              <div className="space-y-1">
                <label className="text-sm font-medium">Rack</label>
                <Input type="number" value={form.rack} onChange={(e) => setForm({ ...form, rack: parseInt(e.target.value) })} />
              </div>
              <div className="col-span-2 space-y-1">
                <label className="text-sm font-medium">توضیحات</label>
                <textarea className="h-20 w-full rounded-lg border border-border bg-background px-3 py-2 text-sm" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} placeholder="توضیحات..." />
              </div>
            </div>
            <Button className="w-full" onClick={handleSubmit} disabled={loading}>{loading ? "در حال ایجاد..." : "ایجاد PLC"}</Button>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
