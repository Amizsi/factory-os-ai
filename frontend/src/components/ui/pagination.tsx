"use client";
import React from "react";
import { cn } from "@/lib/utils";
import { ChevronLeft, ChevronRight, ChevronsLeft, ChevronsRight } from "lucide-react";

export interface PaginationProps {
  page: number;
  totalPages: number;
  onPageChange: (page: number) => void;
  showFirstLast?: boolean;
  showInfo?: boolean;
  className?: string;
}

export function Pagination({ page, totalPages, onPageChange, showFirstLast = true, showInfo = true, className }: PaginationProps) {
  if (totalPages <= 1) return null;

  const getPages = () => {
    const pages: (number | "...")[] = [];
    const delta = 2;
    const start = Math.max(2, page - delta);
    const end = Math.min(totalPages - 1, page + delta);

    pages.push(1);
    if (start > 2) pages.push("...");
    for (let i = start; i <= end; i++) pages.push(i);
    if (end < totalPages - 1) pages.push("...");
    if (totalPages > 1) pages.push(totalPages);

    return pages;
  };

  const btnBase = "h-8 w-8 rounded-lg text-sm transition-colors flex items-center justify-center disabled:opacity-30 disabled:cursor-not-allowed";

  return (
    <div className={cn("flex items-center justify-between", className)}>
      {showInfo && (
        <p className="text-sm text-muted-foreground">
          صفحه {page} از {totalPages}
        </p>
      )}
      <div className="flex items-center gap-1">
        {showFirstLast && (
          <button onClick={() => onPageChange(1)} disabled={page === 1} className={btnBase}>
            <ChevronsRight className="h-4 w-4" />
          </button>
        )}
        <button onClick={() => onPageChange(page - 1)} disabled={page === 1} className={btnBase}>
          <ChevronRight className="h-4 w-4" />
        </button>

        {getPages().map((p, i) =>
          p === "..." ? (
            <span key={`ellipsis-${i}`} className="h-8 w-8 flex items-center justify-center text-xs text-muted-foreground">
              ...
            </span>
          ) : (
            <button
              key={p}
              onClick={() => onPageChange(p)}
              className={cn(btnBase, p === page ? "bg-primary text-white" : "hover:bg-muted border border-border")}
            >
              {p}
            </button>
          )
        )}

        <button onClick={() => onPageChange(page + 1)} disabled={page === totalPages} className={btnBase}>
          <ChevronLeft className="h-4 w-4" />
        </button>
        {showFirstLast && (
          <button onClick={() => onPageChange(totalPages)} disabled={page === totalPages} className={btnBase}>
            <ChevronsLeft className="h-4 w-4" />
          </button>
        )}
      </div>
    </div>
  );
}
