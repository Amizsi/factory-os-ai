"use client";
import { useState, useMemo } from "react";
import { cn } from "@/lib/utils";
import { Search, ChevronUp, ChevronDown, ChevronLeft, ChevronRight, ChevronsLeft, ChevronsRight } from "lucide-react";
import { Skeleton } from "./skeleton";
import { EmptyState } from "./empty-state";
import { LoadingState } from "./loading-state";

export interface Column<T> {
  key: string;
  title: string;
  render?: (item: T) => React.ReactNode;
  sortable?: boolean;
  width?: string;
  align?: "right" | "left" | "center";
}

export interface DataTableProps<T> {
  columns: Column<T>[];
  data: T[];
  loading?: boolean;
  searchPlaceholder?: string;
  onSearch?: (query: string) => void;
  actions?: React.ReactNode;
  onRowClick?: (item: T) => void;
  sortable?: boolean;
  pageSize?: number;
  emptyTitle?: string;
  emptyDescription?: string;
  className?: string;
}

export function DataTable<T extends Record<string, any>>({
  columns, data, loading, searchPlaceholder = "جستجو...",
  onSearch, actions, onRowClick, sortable = false,
  pageSize = 20, emptyTitle, emptyDescription, className,
}: DataTableProps<T>) {
  const [page, setPage] = useState(1);
  const [sortKey, setSortKey] = useState<string | null>(null);
  const [sortDir, setSortDir] = useState<"asc" | "desc">("asc");

  const sortedData = useMemo(() => {
    if (!sortKey) return data;
    return [...data].sort((a, b) => {
      const aVal = a[sortKey];
      const bVal = b[sortKey];
      if (aVal == null) return 1;
      if (bVal == null) return -1;
      const cmp = typeof aVal === "number" ? aVal - bVal : String(aVal).localeCompare(String(bVal));
      return sortDir === "asc" ? cmp : -cmp;
    });
  }, [data, sortKey, sortDir]);

  const totalPages = Math.ceil(sortedData.length / pageSize);
  const paginatedData = sortedData.slice((page - 1) * pageSize, page * pageSize);

  const handleSort = (key: string) => {
    if (sortKey === key) {
      setSortDir((d) => (d === "asc" ? "desc" : "asc"));
    } else {
      setSortKey(key);
      setSortDir("asc");
    }
  };

  return (
    <div className={cn("space-y-4", className)}>
      <div className="flex items-center gap-3">
        {onSearch && (
          <div className="relative flex-1 max-w-sm">
            <Search className="absolute right-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <input
              className="h-10 w-full rounded-lg border border-border bg-background pr-10 pl-3 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50"
              placeholder={searchPlaceholder}
              onChange={(e) => onSearch(e.target.value)}
            />
          </div>
        )}
        {actions && <div className="mr-auto flex items-center gap-2">{actions}</div>}
      </div>

      <div className="rounded-xl border border-border overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-muted/50">
                {columns.map((col) => (
                  <th
                    key={col.key}
                    className={cn(
                      "px-4 py-3 text-sm font-medium text-muted-foreground",
                      col.align === "center" && "text-center",
                      col.align === "left" && "text-left",
                      sortable && col.sortable !== false && "cursor-pointer select-none hover:text-foreground"
                    )}
                    style={col.width ? { width: col.width } : undefined}
                    onClick={() => sortable && col.sortable !== false && handleSort(col.key)}
                  >
                    <div className={cn("flex items-center gap-1", col.align === "center" && "justify-center", col.align === "left" && "justify-start")}>
                      {col.title}
                      {sortable && col.sortable !== false && sortKey === col.key && (
                        sortDir === "asc" ? <ChevronUp className="h-3 w-3" /> : <ChevronDown className="h-3 w-3" />
                      )}
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {loading ? (
                Array.from({ length: 5 }).map((_, i) => (
                  <tr key={i} className="border-t border-border">
                    {columns.map((col) => (
                      <td key={col.key} className="px-4 py-3"><Skeleton className="h-4 w-full" /></td>
                    ))}
                  </tr>
                ))
              ) : paginatedData.length === 0 ? (
                <tr>
                  <td colSpan={columns.length}>
                    <EmptyState
                      title={emptyTitle || "داده‌ای یافت نشد"}
                      description={emptyDescription}
                      variant="search"
                    />
                  </td>
                </tr>
              ) : (
                paginatedData.map((item, i) => (
                  <tr
                    key={item.id || i}
                    className={cn(
                      "border-t border-border transition-colors hover:bg-muted/30",
                      onRowClick && "cursor-pointer"
                    )}
                    onClick={() => onRowClick?.(item)}
                  >
                    {columns.map((col) => (
                      <td
                        key={col.key}
                        className={cn(
                          "px-4 py-3 text-sm",
                          col.align === "center" && "text-center",
                          col.align === "left" && "text-left"
                        )}
                      >
                        {col.render ? col.render(item) : item[col.key]}
                      </td>
                    ))}
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {totalPages > 1 && (
        <div className="flex items-center justify-between">
          <p className="text-sm text-muted-foreground">
            صفحه {page} از {totalPages}
          </p>
          <div className="flex items-center gap-1">
            <button onClick={() => setPage(1)} disabled={page === 1}
              className="h-8 w-8 rounded-lg flex items-center justify-center disabled:opacity-30 hover:bg-muted transition-colors">
              <ChevronsRight className="h-4 w-4" />
            </button>
            <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}
              className="h-8 w-8 rounded-lg flex items-center justify-center disabled:opacity-30 hover:bg-muted transition-colors">
              <ChevronRight className="h-4 w-4" />
            </button>
            {Array.from({ length: Math.min(totalPages, 7) }).map((_, i) => {
              const start = Math.max(1, Math.min(page - 3, totalPages - 6));
              const p = start + i;
              if (p > totalPages) return null;
              return (
                <button key={p} onClick={() => setPage(p)}
                  className={cn(
                    "h-8 w-8 rounded-lg text-sm transition-colors",
                    p === page ? "bg-primary text-white" : "border border-border hover:bg-muted"
                  )}>
                  {p}
                </button>
              );
            })}
            <button onClick={() => setPage(p => Math.min(totalPages, p + 1))} disabled={page === totalPages}
              className="h-8 w-8 rounded-lg flex items-center justify-center disabled:opacity-30 hover:bg-muted transition-colors">
              <ChevronLeft className="h-4 w-4" />
            </button>
            <button onClick={() => setPage(totalPages)} disabled={page === totalPages}
              className="h-8 w-8 rounded-lg flex items-center justify-center disabled:opacity-30 hover:bg-muted transition-colors">
              <ChevronsLeft className="h-4 w-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
