import React from "react";
import Link from "next/link";
import { cn } from "@/lib/utils";
import { ChevronLeft, Home } from "lucide-react";

export interface BreadcrumbItem {
  label: string;
  href?: string;
}

export interface BreadcrumbProps {
  items: BreadcrumbItem[];
  showHome?: boolean;
  className?: string;
}

export function Breadcrumb({ items, showHome = true, className }: BreadcrumbProps) {
  return (
    <nav className={cn("flex items-center gap-1 text-sm", className)} aria-label="Breadcrumb">
      {showHome && (
        <>
          <Link href="/dashboard" className="text-muted-foreground hover:text-foreground transition-colors p-0.5">
            <Home className="h-4 w-4" />
          </Link>
          <ChevronLeft className="h-4 w-4 text-muted-foreground/50" />
        </>
      )}
      {items.map((item, i) => {
        const isLast = i === items.length - 1;
        return (
          <React.Fragment key={i}>
            {item.href && !isLast ? (
              <Link href={item.href} className="text-muted-foreground hover:text-foreground transition-colors">
                {item.label}
              </Link>
            ) : (
              <span className={cn(isLast ? "text-foreground font-medium" : "text-muted-foreground")}>
                {item.label}
              </span>
            )}
            {!isLast && <ChevronLeft className="h-4 w-4 text-muted-foreground/50" />}
          </React.Fragment>
        );
      })}
    </nav>
  );
}
