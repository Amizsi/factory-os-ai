import React from "react";
import { cn } from "@/lib/utils";
import { AlertTriangle, RefreshCw } from "lucide-react";
import { Button } from "./button";

export interface ErrorStateProps {
  title?: string;
  message?: string;
  error?: Error | null;
  onRetry?: () => void;
  fullPage?: boolean;
  className?: string;
}

export function ErrorState({
  title = "خطایی رخ داد",
  message = "امکان پردازش درخواست وجود ندارد. لطفاً دوباره تلاش کنید.",
  error,
  onRetry,
  fullPage,
  className,
}: ErrorStateProps) {
  return (
    <div
      className={cn(
        "flex flex-col items-center justify-center",
        fullPage ? "min-h-[60vh]" : "py-16",
        className
      )}
    >
      <div className="rounded-full bg-red-50 dark:bg-red-900/20 p-4 mb-4">
        <AlertTriangle className="h-10 w-10 text-red-500" />
      </div>
      <h3 className="text-lg font-semibold text-foreground mb-1">{title}</h3>
      <p className="text-sm text-muted-foreground text-center max-w-md mb-2">{message}</p>
      {error && process.env.NODE_ENV === "development" && (
        <pre className="text-xs text-red-500 bg-red-50 dark:bg-red-900/10 rounded-lg p-3 max-w-md mb-4 overflow-auto">
          {error.message}
        </pre>
      )}
      {onRetry && (
        <Button onClick={onRetry} variant="outline" size="sm" icon={<RefreshCw className="h-4 w-4" />}>
          تلاش مجدد
        </Button>
      )}
    </div>
  );
}
