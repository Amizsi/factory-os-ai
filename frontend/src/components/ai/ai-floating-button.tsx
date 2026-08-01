"use client";
import { useState } from "react";
import { useRouter, useParams } from "next/navigation";
import { Sparkles, X } from "lucide-react";
import { cn } from "@/lib/utils";

export function AIFloatingButton() {
  const [isOpen, setIsOpen] = useState(false);
  const router = useRouter();
  const params = useParams();
  const factoryId = params?.id;

  return (
    <>
      {isOpen && (
        <div className="fixed bottom-20 right-6 z-50 flex flex-col gap-2">
          <QuickAction label="تحلیل" onClick={() => { setIsOpen(false); router.push("/factory/" + factoryId + "/ai/analytics"); }} />
          <QuickAction label="Copilot" onClick={() => { setIsOpen(false); router.push("/factory/" + factoryId + "/ai/copilot"); }} />
          <QuickAction label="خروجی" onClick={() => { setIsOpen(false); router.push("/factory/" + factoryId + "/ai/export"); }} />
        </div>
      )}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className={cn(
          "fixed bottom-6 right-6 z-50 w-14 h-14 rounded-full flex items-center justify-center shadow-xl transition-all duration-300",
          isOpen ? "bg-red-500 rotate-90" : "bg-gradient-to-r from-violet-600 to-blue-600 hover:scale-110"
        )}
      >
        {isOpen ? <X className="h-6 w-6 text-white" /> : <Sparkles className="h-6 w-6 text-white" />}
      </button>
    </>
  );
}

function QuickAction({ label, onClick }: { label: string; onClick: () => void }) {
  return (
    <button
      onClick={onClick}
      className="bg-white dark:bg-slate-800 shadow-lg rounded-full px-4 py-2 text-sm font-medium hover:bg-violet-50 dark:hover:bg-violet-900/30 transition-all animate-fade-in"
    >
      {label}
    </button>
  );
}
