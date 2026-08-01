"use client";
import { useTheme } from "next-themes";
import { Sun, Moon, Monitor } from "lucide-react";
import { useState } from "react";

export function ThemeToggle() {
  const { theme, setTheme } = useTheme();
  const [open, setOpen] = useState(false);

  const themes = [
    { value: "light", icon: Sun, label: "روشن" },
    { value: "dark", icon: Moon, label: "تاریک" },
    { value: "system", icon: Monitor, label: "سیستم" },
  ];

  return (
    <div className="relative">
      <button onClick={() => setOpen(!open)} className="rounded-lg p-2 hover:bg-muted">
        {theme === "dark" ? <Moon className="h-4 w-4" /> : <Sun className="h-4 w-4" />}
      </button>
      {open && (
        <>
          <div className="fixed inset-0 z-10" onClick={() => setOpen(false)} />
          <div className="absolute left-0 top-full z-20 mt-1 w-36 rounded-xl border border-border bg-card p-1 shadow-lg">
            {themes.map((t) => {
              const Icon = t.icon;
              return (
                <button key={t.value} onClick={() => { setTheme(t.value); setOpen(false); }}
                  className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm hover:bg-muted">
                  <Icon className="h-4 w-4" /> {t.label}
                </button>
              );
            })}
          </div>
        </>
      )}
    </div>
  );
}
