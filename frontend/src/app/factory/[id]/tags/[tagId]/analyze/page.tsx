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
