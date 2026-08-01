"use client";
import { useState } from "react";
import { AppShell } from "@/components/layout/app-shell";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Tabs } from "@/components/ui/tabs";
import { Badge } from "@/components/ui/badge";
import { Breadcrumb } from "@/components/ui/breadcrumb";
import { Search, BookOpen, Video, HelpCircle, FileText, MessageSquare, ChevronLeft, ExternalLink } from "lucide-react";

const FAQS = [
  { q: "چگونه می‌توانم یک کارخانه جدید اضافه کنم؟", a: "وارد پنل مدیریت شوید، از بخش کارخانه‌ها گزینه ایجاد کارخانه جدید را انتخاب کنید.", category: "مدیریت" },
  { q: "چگونه کاربر جدید به سیستم اضافه کنم؟", a: "از بخش کاربران، گزینه دعوت کاربر جدید را انتخاب کنید. ایمیل کاربر را وارد کرده و نقش مورد نظر را تعیین کنید.", category: "مدیریت" },
  { q: " چگونه لایسنس را تمدید کنم؟", a: "از بخش لایسنس‌ها، روی لایسنس مورد نظر کلیک کرده و گزینه تمدید را انتخاب کنید.", category: "لایسنس" },
  { q: "چگونه به API دسترسی داشته باشم؟", a: "از بخش Developer Center > API Explorer می‌توانید مستندات API و کلیدهای دسترسی را مدیریت کنید.", category: "توسعه" },
  { q: "چگونه گزارش سفارشی بسازم؟", a: "از پورتال گزارش‌ها، گزینه ایجاد گزارش جدید را انتخاب کنید. می‌توانید از قالب‌های آماده استفاده کنید.", category: "گزارشات" },
  { q: "چگونه اعلان دریافت کنم؟", a: "از بخش تنظیمات > اعلان‌ها می‌توانید روش‌های دریافت اعلان را تنظیم کنید.", category: "تنظیمات" },
  { q: "داده‌های من چگونه پشتیبان‌گیری می‌شود؟", a: "سیستم به صورت خودکار روزانه از تمام داده‌ها پشتیبان‌گیری می‌کند. از بخش Backup می‌توانید وضعیت را مشاهده کنید.", category: "سیستم" },
  { q: "چگونه می‌توانم نقش و مجوز تعریف کنم؟", a: "از بخش نقش‌ها و مجوزها می‌توانید نقش‌های سفارشی با مجوزهای دلخواه ایجاد کنید.", category: "مدیریت" },
];

const GUIDES = [
  { title: "شروع سریع", description: "آشنایی اولیه با سیستم در ۱۰ دقیقه", icon: "BookOpen", time: "۱۰ دقیقه" },
  { title: "مدیریت کارخانه", description: "ایجاد و پیکربندی کارخانه جدید", icon: "Factory", time: "۱۵ دقیقه" },
  { title: "مدیریت کاربران", description: "افزودن، ویرایش و مدیریت دسترسی کاربران", icon: "Users", time: "۱۰ دقیقه" },
  { title: "تنظیمات امنیتی", description: "پیکربندی امنیت و احراز هویت", icon: "Shield", time: "۲۰ دقیقه" },
  { title: "اتصال به تجهیزات", description: "اتصال PLC و MQTT به سیستم", icon: "Cable", time: "۳۰ دقیقه" },
  { title: "تحلیل داده", description: "ایجاد و مدیریت تحلیل‌های داده", icon: "BarChart3", time: "۱۵ دقیقه" },
  { title: "گزارش‌گیری", description: "ساخت گزارش‌های سفارشی", icon: "FileText", time: "۲۰ دقیقه" },
  { title: "هوش مصنوعی", description: "استفاده از قابلیت‌های AI", icon: "Brain", time: "۲۵ دقیقه" },
];

export default function HelpPage() {
  const [tab, setTab] = useState("faq");
  const [search, setSearch] = useState("");

  const filteredFAQs = FAQS.filter((f) =>
    f.q.includes(search) || f.a.includes(search) || f.category.includes(search)
  );

  return (
    <AppShell>
      <div className="space-y-6 p-4 lg:p-6 max-w-5xl mx-auto">
        <div>
          <Breadcrumb items={[{ label: "راهنما" }]} />
          <h1 className="text-2xl font-bold mt-2">مرکز راهنما</h1>
          <p className="text-sm text-muted-foreground">راهنما، مستندات و آموزش‌های FactoryOS</p>
        </div>

        <div className="relative max-w-md">
          <Search className="absolute right-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <input
            className="h-11 w-full rounded-xl border border-border bg-background pr-10 pl-4 text-sm focus:outline-none focus:ring-2 focus:ring-primary/20"
            placeholder="جستجو در راهنما..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        <Tabs
          tabs={[
            { id: "faq", label: "سوالات متداول", icon: <HelpCircle className="h-4 w-4" /> },
            { id: "guides", label: "راهنماهای تصویری", icon: <BookOpen className="h-4 w-4" /> },
            { id: "docs", label: "مستندات", icon: <FileText className="h-4 w-4" /> },
            { id: "support", label: "پشتیبانی", icon: <MessageSquare className="h-4 w-4" /> },
          ]}
          activeTab={tab}
          onChange={setTab}
        />

        {tab === "faq" && (
          <div className="space-y-3">
            {filteredFAQs.length === 0 ? (
              <p className="text-center text-muted-foreground py-12">نتیجه‌ای یافت نشد</p>
            ) : (
              filteredFAQs.map((faq, i) => (
                <details key={i} className="group rounded-xl border border-border bg-card overflow-hidden">
                  <summary className="flex items-center justify-between p-4 cursor-pointer hover:bg-muted/50 transition-colors list-none">
                    <div className="flex items-center gap-3">
                      <span className="text-sm font-medium">{faq.q}</span>
                      <Badge variant="secondary" size="sm">{faq.category}</Badge>
                    </div>
                    <ChevronLeft className="h-4 w-4 text-muted-foreground transition-transform group-open:-rotate-90" />
                  </summary>
                  <div className="px-4 pb-4 pt-0 text-sm text-muted-foreground border-t border-border">
                    <p className="pt-3">{faq.a}</p>
                  </div>
                </details>
              ))
            )}
          </div>
        )}

        {tab === "guides" && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {GUIDES.map((guide, i) => (
              <Card key={i} hover className="cursor-pointer">
                <CardContent className="p-5 flex items-start gap-4">
                  <div className="h-10 w-10 rounded-xl bg-primary/10 flex items-center justify-center shrink-0">
                    <BookOpen className="h-5 w-5 text-primary" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <h3 className="text-sm font-medium">{guide.title}</h3>
                    <p className="text-xs text-muted-foreground mt-0.5">{guide.description}</p>
                    <span className="text-[10px] text-muted-foreground mt-1 inline-block">{guide.time}</span>
                  </div>
                  <ExternalLink className="h-4 w-4 text-muted-foreground shrink-0" />
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {tab === "docs" && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {[
              { title: "مستندات API", desc: "راهنمای کامل REST API", pages: 24 },
              { title: "راهنمای اتصال PLC", desc: "اتصال به انواع PLC", pages: 18 },
              { title: "راهنمای امنیت", desc: "تنظیمات امنیتی", pages: 12 },
              { title: "راهنمای گزارش‌گیری", desc: "ساخت گزارش", pages: 16 },
              { title: "راهنمای AI", desc: "هوش مصنوعی", pages: 20 },
              { title: "راهنمای API Webhook", desc: "Webhook integration", pages: 8 },
            ].map((doc, i) => (
              <Card key={i} hover className="cursor-pointer">
                <CardContent className="p-5 space-y-2">
                  <FileText className="h-8 w-8 text-primary" />
                  <h3 className="text-sm font-medium">{doc.title}</h3>
                  <p className="text-xs text-muted-foreground">{doc.desc}</p>
                  <span className="text-[10px] text-muted-foreground">{doc.pages} صفحه</span>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {tab === "support" && (
          <Card>
            <CardContent className="p-6 text-center space-y-4">
              <MessageSquare className="h-12 w-12 text-primary mx-auto" />
              <h2 className="text-lg font-semibold">پشتیبانی FactoryOS</h2>
              <p className="text-sm text-muted-foreground max-w-md mx-auto">
                تیم پشتیبانی ۲۴ ساعته آماده پاسخگویی به سوالات شماست.
              </p>
              <div className="flex items-center justify-center gap-4 pt-2">
                <div className="text-center">
                  <p className="text-lg font-bold">۰۲۱-۱۲۳۴۵</p>
                  <p className="text-xs text-muted-foreground">تلفن پشتیبانی</p>
                </div>
                <div className="text-center">
                  <p className="text-lg font-bold">support@factoryos.com</p>
                  <p className="text-xs text-muted-foreground">ایمیل</p>
                </div>
              </div>
            </CardContent>
          </Card>
        )}
      </div>
    </AppShell>
  );
}
