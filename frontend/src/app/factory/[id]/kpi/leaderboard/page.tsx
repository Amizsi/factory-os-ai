"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { scoreRecordAPI } from "@/lib/api";
import { Medal, Trophy, ArrowLeft, Star } from "lucide-react";

const medals = ["🥇", "🥈", "🥉"];

export default function LeaderboardPage() {
  const { id: factoryId } = useParams();
  const router = useRouter();
  const { data: lbRes } = useQuery({ queryKey: ["leaderboard", factoryId], queryFn: () => scoreRecordAPI.leaderboard().then(r => r.data) });
  const leaderboard = Array.isArray(lbRes?.results || lbRes) ? (lbRes?.results || lbRes || []) : [];

  return (
    <AppShell>
      <div className="space-y-6 p-6" dir="rtl">
        <div className="flex items-center gap-3">
          <span className="cursor-pointer" onClick={() => router.back()}><ArrowLeft className="h-5 w-5" /></span>
          <Trophy className="h-6 w-6 text-amber-500" />
          <h1 className="text-2xl font-bold">جدول رتبه‌بندی</h1>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          {leaderboard.slice(0, 3).map((r: any, i: number) => (
            <Card key={i} className={`text-center ${i === 0 ? "border-amber-400 shadow-lg" : ""}`}>
              <CardContent className="pt-6">
                <div className="text-4xl mb-2">{medals[i] || "🏅"}</div>
                <p className="font-bold text-lg">{r.employee_name || r.name || "---"}</p>
                <p className="text-2xl font-bold text-amber-600 mt-2">{r.total_score ?? r.score ?? 0}</p>
                <p className="text-xs text-muted-foreground">امتیاز</p>
              </CardContent>
            </Card>
          ))}
        </div>
        <Card>
          <CardHeader><CardTitle>رتبه‌بندی کامل</CardTitle></CardHeader>
          <CardContent>
            {leaderboard.length === 0 ? <p className="text-muted-foreground">داده‌ای موجود نیست</p> : (
              <div className="space-y-1">{leaderboard.map((r: any, i: number) => (
                <div key={r.id || i} className="flex items-center justify-between p-3 border-b last:border-0 hover:bg-muted/50 rounded">
                  <div className="flex items-center gap-3">
                    <span className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold ${i < 3 ? "bg-amber-100 text-amber-700" : "bg-muted text-muted-foreground"}`}>{i + 1}</span>
                    <div><p className="font-medium">{r.employee_name || r.name || "-"}</p><p className="text-xs text-muted-foreground">{r.position || r.department || ""}</p></div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Star className="h-4 w-4 text-amber-500" />
                    <span className="font-bold text-lg">{r.total_score ?? r.score ?? 0}</span>
                  </div>
                </div>
              ))}</div>
            )}
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
