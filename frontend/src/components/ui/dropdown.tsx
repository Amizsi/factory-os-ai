"use client";
import React, { useState, useRef, useEffect } from "react";
import { cn } from "@/lib/utils";

export interface DropdownItem {
  label: string;
  icon?: React.ReactNode;
  onClick: () => void;
  disabled?: boolean;
  danger?: boolean;
  separator?: boolean;
}

export interface DropdownProps {
  trigger: React.ReactNode;
  items: DropdownItem[];
  align?: "start" | "end";
  className?: string;
}

export function Dropdown({ trigger, items, align = "end", className }: DropdownProps) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  return (
    <div ref={ref} className="relative inline-flex" onMouseLeave={() => setOpen(false)}>
      <div onClick={() => setOpen(!open)}>{trigger}</div>
      {open && (
        <>
          <div className="fixed inset-0 z-10" onClick={() => setOpen(false)} />
          <div
            className={cn(
              "absolute top-full z-20 mt-1 min-w-[180px] rounded-xl border border-border bg-card p-1 shadow-lg",
              align === "end" ? "left-0" : "right-0",
              className
            )}
          >
            {items.map((item, i) => (
              <React.Fragment key={i}>
                {item.separator && <hr className="my-1 border-border" />}
                <button
                  onClick={() => { if (!item.disabled) { item.onClick(); setOpen(false); } }}
                  disabled={item.disabled}
                  className={cn(
                    "flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm transition-colors",
                    item.danger ? "text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20" : "hover:bg-muted",
                    item.disabled && "opacity-50 cursor-not-allowed"
                  )}
                >
                  {item.icon}
                  {item.label}
                </button>
              </React.Fragment>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
