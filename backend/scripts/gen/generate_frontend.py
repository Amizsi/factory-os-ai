"""
Generate FactoryOS Frontend (Next.js 14 + TypeScript + Tailwind + shadcn/ui)
Run: python generate_frontend.py
"""
import os, pathlib

BASE = pathlib.Path(r"C:\Users\EXOLAP\Desktop\home made\factoryos_v2\frontend")

def write(path, content):
    p = BASE / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding='utf-8')
    print(f"  [OK] {path}")


# ================================================================
# package.json
# ================================================================
write('package.json', '''{
  "name": "factoryos-frontend",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint"
  },
  "dependencies": {
    "next": "^14.2.0",
    "react": "^18.3.0",
    "react-dom": "^18.3.0",
    "next-auth": "^4.24.0",
    "next-themes": "^0.4.6",
    "axios": "^1.7.0",
    "zustand": "^4.5.0",
    "lucide-react": "^0.400.0",
    "clsx": "^2.1.0",
    "tailwind-merge": "^2.3.0",
    "framer-motion": "^11.0.0",
    "recharts": "^2.12.0",
    "date-fns": "^3.6.0",
    "react-hot-toast": "^2.6.0",
    "react-hook-form": "^7.51.0",
    "zod": "^3.22.0",
    "@hookform/resolvers": "^3.3.0",
    "@tanstack/react-query": "^5.40.0",
    "@tanstack/react-table": "^8.16.0"
  },
  "devDependencies": {
    "@types/node": "^20.12.0",
    "@types/react": "^18.3.0",
    "@types/react-dom": "^18.3.0",
    "typescript": "^5.4.0",
    "tailwindcss": "^3.4.0",
    "postcss": "^8.4.0",
    "autoprefixer": "^10.4.0",
    "eslint": "^8.57.0",
    "eslint-config-next": "^14.2.0"
  }
}
''')

# ================================================================
# Config files
# ================================================================
write('next.config.js', '''/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  images: {
    domains: ['localhost', '127.0.0.1', 'factoryos.com'],
  },
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/:path*`,
      },
    ];
  },
};

module.exports = nextConfig;
''')

write('tsconfig.json', '''{
  "compilerOptions": {
    "target": "es5",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "plugins": [{ "name": "next" }],
    "paths": { "@/*": ["./src/*"] }
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
  "exclude": ["node_modules"]
}
''')

write('tailwind.config.ts', '''import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        background: "hsl(var(--background))",
        foreground: "hsl(var(--foreground))",
        card: {
          DEFAULT: "hsl(var(--card))",
          foreground: "hsl(var(--card-foreground))",
        },
        primary: {
          DEFAULT: "hsl(var(--primary))",
          foreground: "hsl(var(--primary-foreground))",
          50: "#eff6ff", 100: "#dbeafe", 200: "#bfdbfe", 300: "#93c5fd",
          400: "#60a5fa", 500: "#3b82f6", 600: "#2563eb", 700: "#1d4ed8",
          800: "#1e40af", 900: "#1e3a8a", 950: "#172554",
        },
        muted: {
          DEFAULT: "hsl(var(--muted))",
          foreground: "hsl(var(--muted-foreground))",
        },
        border: "hsl(var(--border))",
        ring: "hsl(var(--ring))",
        surface: {
          light: "#ffffff", dark: "#1a1a2e",
        },
      },
      fontFamily: {
        sans: ["Vazirmatn", "IRANSans", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
      animation: {
        "fade-in": "fadeIn 0.3s ease-in-out",
        "slide-up": "slideUp 0.3s ease-out",
        "slide-in-right": "slideInRight 0.3s ease-out",
      },
      keyframes: {
        fadeIn: { "0%": { opacity: "0" }, "100%": { opacity: "1" } },
        slideUp: { "0%": { opacity: "0", transform: "translateY(10px)" }, "100%": { opacity: "1", transform: "translateY(0)" } },
        slideInRight: { "0%": { transform: "translateX(100%)" }, "100%": { transform: "translateX(0)" } },
      },
    },
  },
  plugins: [],
};

export default config;
''')

write('postcss.config.js', '''module.exports = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
};
''')

write('.env.local', '''NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_NAME=FactoryOS
NEXT_PUBLIC_APP_FA_NAME=فکتوری‌اواس
''')

# ================================================================
# Lib: API client, auth, utils
# ================================================================
write('src/lib/api.ts', '''import axios, { AxiosError } from "axios";

const api = axios.create({
  baseURL: "/api",
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("access_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  async (error: AxiosError) => {
    const originalRequest = error.config as any;
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      const refresh = localStorage.getItem("refresh_token");
      if (refresh) {
        try {
          const { data } = await axios.post("/api/auth/refresh/", { refresh_token: refresh });
          localStorage.setItem("access_token", data.access_token);
          originalRequest.headers.Authorization = `Bearer ${data.access_token}`;
          return api(originalRequest);
        } catch {
          localStorage.removeItem("access_token");
          localStorage.removeItem("refresh_token");
          window.location.href = "/login";
        }
      }
    }
    return Promise.reject(error);
  }
);

export default api;

// API helpers
export const authAPI = {
  login: (data: { email: string; password: string; device_name?: string }) =>
    api.post("/auth/login/", data),
  verifyMFA: (data: { code: string; session_id: string; method: string }) =>
    api.post("/auth/verify_mfa/", data),
  logout: (refresh_token: string) => api.post("/auth/logout/", { refresh_token }),
  me: () => api.get("/auth/me/"),
  setupMFA: (method: string) => api.post("/auth/setup_mfa/", { method }),
  verifyMFASetup: (code: string) => api.post("/auth/verify_mfa_setup/", { code }),
  disableMFA: () => api.post("/auth/disable_mfa/"),
  changePassword: (data: { current_password: string; new_password: string; confirm_password: string }) =>
    api.post("/auth/change_password/", data),
  updateProfile: (data: any) => api.patch("/auth/update_profile/", data),
};

export const tenantsAPI = {
  list: (params?: any) => api.get("/tenants/", { params }),
  detail: (id: string) => api.get(`/tenants/${id}/`),
  create: (data: any) => api.post("/tenants/", data),
  update: (id: string, data: any) => api.patch(`/tenants/${id}/`, data),
  delete: (id: string) => api.delete(`/tenants/${id}/`),
  suspend: (id: string) => api.post(`/tenants/${id}/suspend/`),
  activate: (id: string) => api.post(`/tenants/${id}/activate/`),
  settings: (id: string) => api.get(`/tenants/${id}/settings/`),
  updateSettings: (id: string, data: any) => api.patch(`/tenants/${id}/settings/`, data),
  stats: (id: string) => api.get(`/tenants/${id}/stats/`),
};

export const usersAPI = {
  list: (params?: any) => api.get("/users/", { params }),
  detail: (id: string) => api.get(`/users/${id}/`),
  create: (data: any) => api.post("/users/", data),
  update: (id: string, data: any) => api.patch(`/users/${id}/`, data),
  delete: (id: string) => api.delete(`/users/${id}/`),
  lock: (id: string) => api.post(`/users/${id}/lock/`),
  unlock: (id: string) => api.post(`/users/${id}/unlock/`),
  resetPassword: (id: string) => api.post(`/users/${id}/reset_password/`),
  sessions: (id: string) => api.get(`/users/${id}/sessions/`),
  loginHistory: (id: string) => api.get(`/users/${id}/login_history/`),
};

export const rolesAPI = {
  list: (params?: any) => api.get("/roles/", { params }),
  detail: (id: string) => api.get(`/roles/${id}/`),
  create: (data: any) => api.post("/roles/", data),
  update: (id: string, data: any) => api.patch(`/roles/${id}/`, data),
  delete: (id: string) => api.delete(`/roles/${id}/`),
  permissions: (id: string) => api.get(`/roles/${id}/permissions/`),
  updatePermissions: (id: string, data: any) => api.post(`/roles/${id}/update_permissions/`, data),
};

export const permissionsAPI = {
  list: (params?: any) => api.get("/permissions/", { params }),
  groups: () => api.get("/permissions/groups/"),
};

export const dashboardAPI = {
  superAdmin: () => api.get("/dashboard/super-admin/"),
  factory: () => api.get("/dashboard/factory/"),
};

export const licensesAPI = {
  list: (params?: any) => api.get("/licenses/", { params }),
  detail: (id: string) => api.get(`/licenses/${id}/`),
  validate: (id: string) => api.post(`/licenses/${id}/validate/`),
  renew: (id: string, days?: number) => api.post(`/licenses/${id}/renew/`, { days }),
  upgrade: (id: string, plan_id: string) => api.post(`/licenses/${id}/upgrade/`, { plan_id }),
};

export const plansAPI = {
  list: () => api.get("/plans/"),
};

export const featuresAPI = {
  list: () => api.get("/features/"),
  check: (id: string) => api.get(`/features/${id}/check/`),
};

export const auditAPI = {
  logs: (params?: any) => api.get("/audit-logs/", { params }),
  activity: (params?: any) => api.get("/activity-logs/", { params }),
  security: (params?: any) => api.get("/security-logs/", { params }),
};

export const errorsAPI = {
  list: (params?: any) => api.get("/errors/", { params }),
  detail: (id: string) => api.get(`/errors/${id}/`),
  resolve: (id: string) => api.post(`/errors/${id}/resolve/`),
  assign: (id: string, user_id: string) => api.post(`/errors/${id}/assign/`, { user_id }),
  addComment: (id: string, text: string) => api.post(`/errors/${id}/add_comment/`, { text }),
};

export const organizationAPI = {
  list: () => api.get("/organization/"),
  tree: () => api.get("/organization/tree/"),
  create: (data: any) => api.post("/organization/", data),
  update: (id: string, data: any) => api.patch(`/organization/${id}/`, data),
  delete: (id: string) => api.delete(`/organization/${id}/`),
  move: (id: string, parent_id: string) => api.post(`/organization/${id}/move/`, { parent_id }),
};

export const securityAPI = {
  policy: () => api.get("/security-policy/"),
  updatePolicy: (data: any) => api.patch("/security-policy/1/", data),
  whitelist: () => api.get("/ip-whitelist/"),
  blacklist: () => api.get("/ip-blacklist/"),
};

export const notificationsAPI = {
  list: () => api.get("/notifications/"),
  markRead: (id: string) => api.post(`/notifications/${id}/mark_read/`),
  markAllRead: () => api.post("/notifications/mark_all_read/"),
};

export const apiKeysAPI = {
  list: () => api.get("/api-keys/"),
  create: (data: any) => api.post("/api-keys/", data),
  revoke: (id: string) => api.post(`/api-keys/${id}/revoke/`),
};

export const supportAPI = {
  tickets: (params?: any) => api.get("/tickets/", { params }),
  createTicket: (data: any) => api.post("/tickets/", data),
  articles: () => api.get("/articles/"),
  announcements: () => api.get("/announcements/"),
};

export const backupAPI = {
  jobs: () => api.get("/backup-jobs/"),
  create: (data: any) => api.post("/backup-jobs/", data),
  restore: (id: string) => api.post(`/backup-jobs/${id}/restore/`),
};

export const schedulerAPI = {
  tasks: () => api.get("/scheduled-tasks/"),
  create: (data: any) => api.post("/scheduled-tasks/", data),
  pause: (id: string) => api.post(`/scheduled-tasks/${id}/pause/`),
  resume: (id: string) => api.post(`/scheduled-tasks/${id}/resume/`),
};

export const monitoringAPI = {
  health: () => api.get("/health/all/"),
  live: () => api.get("/health/live/"),
};
''')

# ================================================================
# Stores (Zustand)
# ================================================================
write('src/stores/auth-store.ts', '''import { create } from "zustand";
import { persist } from "zustand/middleware";

interface User {
  id: string;
  email: string;
  full_name: string;
  avatar?: string;
  is_superuser: boolean;
  mfa_enabled: boolean;
  phone?: string;
  timezone?: string;
  language?: string;
}

interface AuthState {
  user: User | null;
  accessToken: string | null;
  refreshToken: string | null;
  tenantId: string | null;
  isAuthenticated: boolean;
  setAuth: (user: User, access: string, refresh: string, tenantId?: string) => void;
  setUser: (user: User) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      accessToken: null,
      refreshToken: null,
      tenantId: null,
      isAuthenticated: false,
      setAuth: (user, access, refresh, tenantId) => {
        localStorage.setItem("access_token", access);
        localStorage.setItem("refresh_token", refresh);
        set({ user, accessToken: access, refreshToken: refresh, tenantId: tenantId || null, isAuthenticated: true });
      },
      setUser: (user) => set({ user }),
      logout: () => {
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        set({ user: null, accessToken: null, refreshToken: null, tenantId: null, isAuthenticated: false });
      },
    }),
    { name: "factoryos-auth" }
  )
);
''')

write('src/stores/theme-store.ts', '''import { create } from "zustand";
import { persist } from "zustand/middleware";

type Theme = "light" | "dark" | "system";

interface ThemeState {
  theme: Theme;
  sidebarOpen: boolean;
  setTheme: (theme: Theme) => void;
  toggleSidebar: () => void;
}

export const useThemeStore = create<ThemeState>()(
  persist(
    (set) => ({
      theme: "light",
      sidebarOpen: true,
      setTheme: (theme) => set({ theme }),
      toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
    }),
    { name: "factoryos-theme" }
  )
);
''')

write('src/stores/notification-store.ts', '''import { create } from "zustand";

interface Notification {
  id: string;
  title: string;
  message: string;
  notification_type: string;
  priority: string;
  is_read: boolean;
  created_at: string;
}

interface NotificationState {
  notifications: Notification[];
  unreadCount: number;
  setNotifications: (notifications: Notification[]) => void;
  markRead: (id: string) => void;
  addNotification: (n: Notification) => void;
}

export const useNotificationStore = create<NotificationState>((set) => ({
  notifications: [],
  unreadCount: 0,
  setNotifications: (notifications) =>
    set({ notifications, unreadCount: notifications.filter((n) => !n.is_read).length }),
  markRead: (id) =>
    set((s) => ({
      notifications: s.notifications.map((n) => (n.id === id ? { ...n, is_read: true } : n)),
      unreadCount: Math.max(0, s.unreadCount - 1),
    })),
  addNotification: (n) => set((s) => ({ notifications: [n, ...s.notifications], unreadCount: s.unreadCount + 1 })),
}));
''')

# ================================================================
# Lib: utils
# ================================================================
write('src/lib/utils.ts', '''import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(date: string | Date, locale = "fa-IR"): string {
  return new Date(date).toLocaleDateString(locale, {
    year: "numeric",
    month: "long",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function formatNumber(num: number): string {
  return new Intl.NumberFormat("fa-IR").format(num);
}

export function getStatusColor(status: string): string {
  const colors: Record<string, string> = {
    active: "text-green-600 bg-green-50 dark:bg-green-900/20",
    inactive: "text-gray-600 bg-gray-50 dark:bg-gray-900/20",
    pending: "text-yellow-600 bg-yellow-50 dark:bg-yellow-900/20",
    suspended: "text-red-600 bg-red-50 dark:bg-red-900/20",
    archived: "text-blue-600 bg-blue-50 dark:bg-blue-900/20",
    locked: "text-red-600 bg-red-50 dark:bg-red-900/20",
    resolved: "text-green-600 bg-green-50 dark:bg-green-900/20",
    unresolved: "text-orange-600 bg-orange-50 dark:bg-orange-900/20",
  };
  return colors[status] || "text-gray-600 bg-gray-50";
}

export function getStatusLabel(status: string): string {
  const labels: Record<string, string> = {
    active: "فعال",
    inactive: "غیرفعال",
    pending: "در انتظار",
    suspended: "تعلیق شده",
    archived: "بایگانی شده",
    deleted: "حذف شده",
    locked: "قفل شده",
    resolved: "رفع شده",
    unresolved: "بررسی نشده",
    in_progress: "در حال بررسی",
    open: "باز",
    closed: "بسته شده",
  };
  return labels[status] || status;
}
''')

write('src/lib/constants.ts', '''export const MENU_ITEMS = [
  { section: "مدیریت", items: [
    { label: "داشبورد", icon: "LayoutDashboard", href: "/dashboard" },
    { label: "کارخانه‌ها", icon: "Factory", href: "/factories" },
    { label: "کاربران", icon: "Users", href: "/users" },
    { label: "نقش‌ها و مجوزها", icon: "Shield", href: "/roles" },
    { label: "مجوزهای سیستم", icon: "Key", href: "/permissions" },
  ]},
  { section: "سازمان", items: [
    { label: "لایسنس‌ها", icon: "BadgeCheck", href: "/licenses" },
    { label: "ماژول‌ها", icon: "Puzzle", href: "/modules" },
    { label: "سازمان", icon: "Building2", href: "/organization" },
  ]},
  { section: "تنظیمات", items: [
    { label: "تنظیمات سیستم", icon: "Settings", href: "/settings" },
    { label: "مرکز امنیت", icon: "ShieldCheck", href: "/security" },
    { label: "مرکز لاگ‌ها", icon: "ScrollText", href: "/logs" },
  ]},
  { section: "ارتباطات", items: [
    { label: "مرکز اتصالات", icon: "Cable", href: "/connections" },
    { label: "مدیریت API", icon: "Workflow", href: "/api-manager" },
    { label: "اعلان‌ها", icon: "Bell", href: "/notifications" },
  ]},
  { section: "پشتیبانی", items: [
    { label: "پشتیبانی", icon: "Headphones", href: "/support" },
    { label: "مانیتورینگ", icon: "Activity", href: "/monitoring" },
    { label: "بک‌آپ", icon: "Database", href: "/backup" },
    { label: "زمانبندی", icon: "Clock", href: "/scheduler" },
  ]},
  { section: "گزارشات", items: [
    { label: "حسابرسی", icon: "ClipboardCheck", href: "/audit" },
    { label: "فعالیت‌ها", icon: "History", href: "/activity" },
    { label: "خطاها", icon: "AlertTriangle", href: "/errors" },
  ]},
];

export const PERMISSION_GROUPS = [
  { group: "مدیریت کارخانه", module: "tenants", permissions: [
    { code: "tenant:view", name: "مشاهده کارخانه‌ها" },
    { code: "tenant:create", name: "ایجاد کارخانه" },
    { code: "tenant:edit", name: "ویرایش کارخانه" },
    { code: "tenant:delete", name: "حذف کارخانه" },
    { code: "tenant:suspend", name: "تعلیق کارخانه" },
  ]},
  { group: "مدیریت کاربران", module: "accounts", permissions: [
    { code: "user:view", name: "مشاهده کاربران" },
    { code: "user:create", name: "ایجاد کاربر" },
    { code: "user:edit", name: "ویرایش کاربر" },
    { code: "user:delete", name: "حذف کاربر" },
    { code: "user:lock", name: "قفل/رفع قفل" },
    { code: "user:reset_password", name: "تنظیم مجدد رمز" },
    { code: "user:invite", name: "دعوت کاربر" },
  ]},
  { group: "مدیریت نقش‌ها", module: "roles", permissions: [
    { code: "role:view", name: "مشاهده نقش‌ها" },
    { code: "role:create", name: "ایجاد نقش" },
    { code: "role:edit", name: "ویرایش نقش" },
    { code: "role:delete", name: "حذف نقش" },
    { code: "role:assign_permissions", name: "اختصاص مجوز" },
  ]},
  { group: "امنیت", module: "security", permissions: [
    { code: "security:view", name: "مشاهده امنیت" },
    { code: "security:edit_policy", name: "ویرایش خط مشی" },
    { code: "security:manage_ip", name: "مدیریت IP" },
    { code: "security:manage_2fa", name: "مدیریت ۲FA" },
  ]},
  { group: "تنظیمات", module: "settings", permissions: [
    { code: "settings:view", name: "مشاهده تنظیمات" },
    { code: "settings:edit", name: "ویرایش تنظیمات" },
    { code: "settings:security", name: "تنظیمات امنیتی" },
    { code: "settings:branding", name: "تنظیمات ظاهری" },
  ]},
];
''')

# ================================================================
# Global styles
# ================================================================
write('src/app/globals.css', '''@tailwind base;
@tailwind components;
@tailwind utilities;

@font-face {
  font-family: 'Vazirmatn';
  src: url('/fonts/Vazirmatn-Regular.woff2') format('woff2');
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}

@layer base {
  :root {
    --background: 0 0% 98%;
    --foreground: 222 47% 11%;
    --card: 0 0% 100%;
    --card-foreground: 222 47% 11%;
    --primary: 221 83% 53%;
    --primary-foreground: 210 40% 98%;
    --muted: 210 40% 96%;
    --muted-foreground: 215 16% 47%;
    --border: 214 32% 91%;
    --ring: 221 83% 53%;
    --radius: 0.75rem;
  }
  .dark {
    --background: 222 47% 6%;
    --foreground: 210 40% 98%;
    --card: 222 47% 9%;
    --card-foreground: 210 40% 98%;
    --primary: 217 92% 60%;
    --primary-foreground: 210 40% 98%;
    --muted: 217 33% 17%;
    --muted-foreground: 215 20% 65%;
    --border: 217 33% 17%;
    --ring: 224 76% 48%;
  }
}

@layer base {
  * {
    @apply border-[hsl(var(--border))];
  }
  body {
    @apply bg-[hsl(var(--background))] text-[hsl(var(--foreground))] font-sans;
  }
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: hsl(var(--muted-foreground) / 0.3); border-radius: 3px; }

/* Glass effect */
.glass {
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.2);
}
.dark .glass {
  background: rgba(0, 0, 0, 0.5);
  border: 1px solid rgba(255, 255, 255, 0.05);
}

/* Skeleton loading */
.skeleton {
  @apply animate-pulse rounded-md bg-muted;
}
''')

# ================================================================
# Layout: Root layout + Providers
# ================================================================
write('src/app/layout.tsx', '''import type { Metadata } from "next";
import "./globals.css";
import { Providers } from "./providers";

export const metadata: Metadata = {
  title: "FactoryOS — سیستم عامل صنعتی",
  description: "پلتفرم مدیریت یکپارچه کارخانه‌ها",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="fa" dir="rtl" suppressHydrationWarning>
      <head>
        <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>⚙️</text></svg>" />
      </head>
      <body className="min-h-screen bg-background antialiased">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
''')

write('src/app/providers.tsx', '''"use client";
import { ThemeProvider } from "next-themes";
import { Toaster } from "react-hot-toast";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState } from "react";

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(() => new QueryClient({ defaultOptions: { queries: { refetchOnWindowFocus: false } } }));

  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider attribute="class" defaultTheme="light" enableSystem={false}>
        {children}
        <Toaster position="top-center" reverseOrder={false} />
      </ThemeProvider>
    </QueryClientProvider>
  );
}
''')

# ================================================================
# Components: UI primitives
# ================================================================
COMPONENTS = {
    'src/components/ui/button.tsx': '''
import React from "react";
import { cn } from "@/lib/utils";

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "outline" | "ghost" | "danger";
  size?: "sm" | "md" | "lg";
  loading?: boolean;
}

export function Button({
  className, variant = "primary", size = "md", loading, disabled, children, ...props
}: ButtonProps) {
  const base = "inline-flex items-center justify-center gap-2 rounded-lg font-medium transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-primary/50 disabled:opacity-50 disabled:pointer-events-none";
  const variants = {
    primary: "bg-primary text-white hover:bg-primary/90 shadow-sm",
    secondary: "bg-muted text-foreground hover:bg-muted/80",
    outline: "border border-border bg-transparent hover:bg-muted",
    ghost: "hover:bg-muted",
    danger: "bg-red-600 text-white hover:bg-red-700",
  };
  const sizes = { sm: "h-8 px-3 text-sm", md: "h-10 px-4 text-sm", lg: "h-12 px-6 text-base" };

  return (
    <button className={cn(base, variants[variant], sizes[size], className)} disabled={disabled || loading} {...props}>
      {loading && <span className="animate-spin">⟳</span>}
      {children}
    </button>
  );
}
''',

    'src/components/ui/input.tsx': '''
import React from "react";
import { cn } from "@/lib/utils";

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
}

export const Input = React.forwardRef<HTMLInputElement, InputProps>(
  ({ className, label, error, ...props }, ref) => (
    <div className="space-y-1.5">
      {label && <label className="text-sm font-medium text-foreground">{label}</label>}
      <input
        ref={ref}
        className={cn(
          "flex h-10 w-full rounded-lg border border-border bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/50 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50",
          error && "border-red-500 focus-visible:ring-red-500",
          className
        )}
        {...props}
      />
      {error && <p className="text-xs text-red-500">{error}</p>}
    </div>
  )
);
Input.displayName = "Input";
''',

    'src/components/ui/badge.tsx': '''
import { cn, getStatusColor, getStatusLabel } from "@/lib/utils";

export function StatusBadge({ status }: { status: string }) {
  return (
    <span className={cn("inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium", getStatusColor(status))}>
      <span className="h-1.5 w-1.5 rounded-full bg-current" />
      {getStatusLabel(status)}
    </span>
  );
}
''',

    'src/components/ui/card.tsx': '''
import { cn } from "@/lib/utils";

export function Card({ className, children, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={cn("rounded-xl border border-border bg-card text-card-foreground shadow-sm", className)} {...props}>
      {children}
    </div>
  );
}

export function CardHeader({ className, children, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return <div className={cn("flex items-center justify-between p-6 pb-0", className)} {...props}>{children}</div>;
}

export function CardTitle({ className, children, ...props }: React.HTMLAttributes<HTMLHeadingElement>) {
  return <h3 className={cn("text-lg font-semibold", className)} {...props}>{children}</h3>;
}

export function CardContent({ className, children, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return <div className={cn("p-6", className)} {...props}>{children}</div>;
}
''',

    'src/components/ui/metrics-card.tsx': '''
import { cn, formatNumber } from "@/lib/utils";
import { TrendingUp, TrendingDown } from "lucide-react";

interface MetricsCardProps {
  title: string;
  value: number | string;
  trend?: number;
  icon?: React.ReactNode;
  description?: string;
  className?: string;
}

export function MetricsCard({ title, value, trend, icon, description, className }: MetricsCardProps) {
  return (
    <div className={cn("rounded-xl border border-border bg-card p-6 shadow-sm", className)}>
      <div className="flex items-start justify-between">
        <div className="space-y-1">
          <p className="text-sm text-muted-foreground">{title}</p>
          <p className="text-2xl font-bold">{typeof value === "number" ? formatNumber(value) : value}</p>
          {description && <p className="text-xs text-muted-foreground">{description}</p>}
        </div>
        {icon && <div className="rounded-lg bg-primary/10 p-2 text-primary">{icon}</div>}
      </div>
      {trend !== undefined && (
        <div className={cn("mt-3 flex items-center gap-1 text-xs font-medium", trend >= 0 ? "text-green-600" : "text-red-600")}>
          {trend >= 0 ? <TrendingUp className="h-3 w-3" /> : <TrendingDown className="h-3 w-3" />}
          {Math.abs(trend)}% نسبت به ماه قبل
        </div>
      )}
    </div>
  );
}
''',

    'src/components/ui/data-table.tsx': '''
"use client";
import { useState } from "react";
import { cn } from "@/lib/utils";
import { ChevronLeft, ChevronRight, Search } from "lucide-react";

interface Column<T> {
  key: string;
  title: string;
  render?: (item: T) => React.ReactNode;
  sortable?: boolean;
}

interface DataTableProps<T> {
  columns: Column<T>[];
  data: T[];
  loading?: boolean;
  searchPlaceholder?: string;
  onSearch?: (query: string) => void;
  actions?: React.ReactNode;
  onRowClick?: (item: T) => void;
}

export function DataTable<T extends Record<string, any>>({
  columns, data, loading, searchPlaceholder = "جستجو...", onSearch, actions, onRowClick,
}: DataTableProps<T>) {
  const [page, setPage] = useState(1);
  const pageSize = 20;
  const totalPages = Math.ceil(data.length / pageSize);
  const paginatedData = data.slice((page - 1) * pageSize, page * pageSize);

  return (
    <div className="space-y-4">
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
        {actions && <div className="mr-auto">{actions}</div>}
      </div>
      
      <div className="rounded-xl border border-border overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-muted/50">
                {columns.map((col) => (
                  <th key={col.key} className="px-4 py-3 text-right text-sm font-medium text-muted-foreground">
                    {col.title}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {loading ? (
                Array.from({ length: 5 }).map((_, i) => (
                  <tr key={i} className="border-t border-border">
                    {columns.map((col) => (
                      <td key={col.key} className="px-4 py-3"><div className="skeleton h-4 w-24" /></td>
                    ))}
                  </tr>
                ))
              ) : paginatedData.length === 0 ? (
                <tr><td colSpan={columns.length} className="px-4 py-12 text-center text-muted-foreground">داده‌ای یافت نشد</td></tr>
              ) : (
                paginatedData.map((item, i) => (
                  <tr
                    key={i}
                    className={cn("border-t border-border transition-colors hover:bg-muted/30", onRowClick && "cursor-pointer")}
                    onClick={() => onRowClick?.(item)}
                  >
                    {columns.map((col) => (
                      <td key={col.key} className="px-4 py-3 text-sm">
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
          <p className="text-sm text-muted-foreground">صفحه {page} از {totalPages}</p>
          <div className="flex items-center gap-2">
            <button onClick={() => setPage(p => Math.max(1, p-1))} disabled={page === 1}
              className="h-8 w-8 rounded-lg border border-border flex items-center justify-center disabled:opacity-50">
              <ChevronRight className="h-4 w-4" />
            </button>
            {Array.from({ length: Math.min(totalPages, 5) }).map((_, i) => {
              const p = i + 1;
              return (
                <button key={p} onClick={() => setPage(p)}
                  className={cn("h-8 w-8 rounded-lg text-sm", p === page ? "bg-primary text-white" : "border border-border hover:bg-muted")}>
                  {p}
                </button>
              );
            })}
            <button onClick={() => setPage(p => Math.min(totalPages, p+1))} disabled={page === totalPages}
              className="h-8 w-8 rounded-lg border border-border flex items-center justify-center disabled:opacity-50">
              <ChevronLeft className="h-4 w-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
''',
}

for path, content in COMPONENTS.items():
    write(path, content)

# ================================================================
# Layout: App Shell (Sidebar + Topbar)
# ================================================================
write('src/components/layout/app-shell.tsx', '''"use client";
import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import { useAuthStore } from "@/stores/auth-store";
import { useThemeStore } from "@/stores/theme-store";
import { useNotificationStore } from "@/stores/notification-store";
import { ThemeToggle } from "./theme-toggle";
import {
  LayoutDashboard, Factory, Users, Shield, Key, BadgeCheck, Puzzle, Building2,
  Settings, ShieldCheck, ScrollText, Cable, Workflow, Bell, Headphones,
  Activity, Database, Clock, ClipboardCheck, History, AlertTriangle,
  Menu, X, Search, LogOut, User, ChevronDown, HelpCircle,
} from "lucide-react";
import { useEffect } from "react";

const menuSections = [
  { section: "مدیریت", items: [
    { label: "داشبورد", icon: LayoutDashboard, href: "/dashboard" },
    { label: "کارخانه‌ها", icon: Factory, href: "/factories" },
    { label: "کاربران", icon: Users, href: "/users" },
    { label: "نقش‌ها و مجوزها", icon: Shield, href: "/roles" },
    { label: "مجوزهای سیستم", icon: Key, href: "/permissions" },
  ]},
  { section: "سازمان", items: [
    { label: "لایسنس‌ها", icon: BadgeCheck, href: "/licenses" },
    { label: "ماژول‌ها", icon: Puzzle, href: "/modules" },
    { label: "سازمان", icon: Building2, href: "/organization" },
  ]},
  { section: "تنظیمات", items: [
    { label: "تنظیمات سیستم", icon: Settings, href: "/settings" },
    { label: "مرکز امنیت", icon: ShieldCheck, href: "/security" },
    { label: "مرکز لاگ‌ها", icon: ScrollText, href: "/logs" },
  ]},
  { section: "ارتباطات", items: [
    { label: "مرکز اتصالات", icon: Cable, href: "/connections" },
    { label: "مدیریت API", icon: Workflow, href: "/api-manager" },
    { label: "اعلان‌ها", icon: Bell, href: "/notifications" },
  ]},
  { section: "سیستم", items: [
    { label: "پشتیبانی", icon: Headphones, href: "/support" },
    { label: "مانیتورینگ", icon: Activity, href: "/monitoring" },
    { label: "بک‌آپ", icon: Database, href: "/backup" },
    { label: "زمانبندی", icon: Clock, href: "/scheduler" },
    { label: "حسابرسی", icon: ClipboardCheck, href: "/audit" },
    { label: "خطاها", icon: AlertTriangle, href: "/errors" },
  ]},
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { user, logout } = useAuthStore();
  const { sidebarOpen, toggleSidebar } = useThemeStore();
  const { unreadCount } = useNotificationStore();
  const [searchOpen, setSearchOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "k") { e.preventDefault(); setSearchOpen(true); }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, []);

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <aside className={cn(
        "fixed inset-y-0 right-0 z-30 flex flex-col border-l border-border bg-card transition-all duration-300",
        sidebarOpen ? "w-64" : "w-16"
      )}>
        <div className={cn("flex h-14 items-center border-b border-border px-4", sidebarOpen ? "justify-between" : "justify-center")}>
          {sidebarOpen && <span className="text-lg font-bold">🏭 FactoryOS</span>}
          <button onClick={toggleSidebar} className="rounded-lg p-1.5 hover:bg-muted">
            {sidebarOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
          </button>
        </div>
        
        <nav className="flex-1 overflow-y-auto p-2 space-y-1">
          {menuSections.map((section) => (
            <div key={section.section}>
              {sidebarOpen && <p className="px-3 pt-4 pb-1 text-xs font-medium text-muted-foreground">{section.section}</p>}
              {section.items.map((item) => {
                const Icon = item.icon;
                const isActive = pathname.startsWith(item.href);
                return (
                  <Link key={item.href} href={item.href}
                    className={cn(
                      "flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors",
                      isActive ? "bg-primary/10 text-primary font-medium" : "text-foreground/70 hover:bg-muted",
                      !sidebarOpen && "justify-center px-0"
                    )}
                    title={item.label}
                  >
                    <Icon className="h-4 w-4 shrink-0" />
                    {sidebarOpen && <span>{item.label}</span>}
                  </Link>
                );
              })}
            </div>
          ))}
        </nav>

        <div className="border-t border-border p-2">
          <Link href="/profile"
            className={cn("flex items-center gap-3 rounded-lg px-3 py-2 text-sm hover:bg-muted", !sidebarOpen && "justify-center")}>
            <div className="h-8 w-8 rounded-full bg-primary/10 flex items-center justify-center text-primary text-sm font-bold">
              {user?.full_name?.charAt(0) || "U"}
            </div>
            {sidebarOpen && (
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium truncate">{user?.full_name}</p>
                <p className="text-xs text-muted-foreground truncate">{user?.email}</p>
              </div>
            )}
          </Link>
        </div>
      </aside>

      {/* Overlay for mobile */}
      {sidebarOpen && <div className="fixed inset-0 z-20 bg-black/50 md:hidden" onClick={toggleSidebar} />}

      {/* Main Content */}
      <div className={cn("flex flex-1 flex-col transition-all duration-300", sidebarOpen ? "mr-64" : "mr-16")}>
        {/* Top Bar */}
        <header className="sticky top-0 z-10 flex h-14 items-center gap-4 border-b border-border bg-background/80 backdrop-blur-sm px-6">
          <div className="flex-1" />
          
          <button onClick={() => setSearchOpen(true)}
            className="flex items-center gap-2 rounded-lg border border-border px-3 py-1.5 text-sm text-muted-foreground hover:bg-muted">
            <Search className="h-4 w-4" />
            <span className="hidden sm:inline">جستجو...</span>
            <kbd className="hidden sm:inline rounded border border-border px-1.5 text-xs">⌘K</kbd>
          </button>

          <ThemeToggle />

          <Link href="/notifications" className="relative rounded-lg p-2 hover:bg-muted">
            <Bell className="h-4 w-4" />
            {unreadCount > 0 && (
              <span className="absolute -top-0.5 -right-0.5 h-4 min-w-[16px] rounded-full bg-red-600 text-[10px] font-bold text-white flex items-center justify-center px-1">
                {unreadCount > 9 ? "9+" : unreadCount}
              </span>
            )}
          </Link>

          <div className="relative">
            <button onClick={() => setProfileOpen(!profileOpen)} className="flex items-center gap-2 rounded-lg p-1.5 hover:bg-muted">
              <div className="h-7 w-7 rounded-full bg-primary/10 flex items-center justify-center text-primary text-xs font-bold">
                {user?.full_name?.charAt(0) || "U"}
              </div>
              <ChevronDown className="h-3 w-3 text-muted-foreground" />
            </button>
            {profileOpen && (
              <>
                <div className="fixed inset-0 z-10" onClick={() => setProfileOpen(false)} />
                <div className="absolute left-0 top-full z-20 mt-1 w-48 rounded-xl border border-border bg-card p-1 shadow-lg">
                  <Link href="/profile" className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm hover:bg-muted">
                    <User className="h-4 w-4" /> پروفایل
                  </Link>
                  <Link href="/settings" className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm hover:bg-muted">
                    <Settings className="h-4 w-4" /> تنظیمات
                  </Link>
                  <Link href="/support" className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm hover:bg-muted">
                    <HelpCircle className="h-4 w-4" /> پشتیبانی
                  </Link>
                  <hr className="my-1 border-border" />
                  <button onClick={logout} className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-red-600 hover:bg-red-50">
                    <LogOut className="h-4 w-4" /> خروج
                  </button>
                </div>
              </>
            )}
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 overflow-auto p-6">{children}</main>
      </div>

      {/* Command Palette */}
      {searchOpen && (
        <div className="fixed inset-0 z-50 flex items-start justify-center pt-[15vh]">
          <div className="fixed inset-0 bg-black/50" onClick={() => setSearchOpen(false)} />
          <div className="relative z-10 w-full max-w-lg rounded-xl border border-border bg-card shadow-2xl">
            <div className="flex items-center gap-3 border-b border-border px-4 py-3">
              <Search className="h-5 w-5 text-muted-foreground" />
              <input autoFocus className="flex-1 bg-transparent text-sm outline-none" placeholder="جستجوی سریع..." />
              <kbd className="rounded border border-border px-1.5 text-xs text-muted-foreground">ESC</kbd>
            </div>
            <div className="p-2">
              {menuSections.flatMap(s => s.items).map((item) => {
                const Icon = item.icon;
                return (
                  <Link key={item.href} href={item.href} onClick={() => setSearchOpen(false)}
                    className="flex items-center gap-3 rounded-lg px-3 py-2 text-sm hover:bg-muted">
                    <Icon className="h-4 w-4 text-muted-foreground" />
                    {item.label}
                  </Link>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
''')

write('src/components/layout/theme-toggle.tsx', '''"use client";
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
''')

# ================================================================
# Login Page
# ================================================================
write('src/app/(public)/login/page.tsx', '''"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { authAPI } from "@/lib/api";
import { useAuthStore } from "@/stores/auth-store";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import toast from "react-hot-toast";
import { Eye, EyeOff, Loader2 } from "lucide-react";

export default function LoginPage() {
  const router = useRouter();
  const { setAuth } = useAuthStore();
  const [step, setStep] = useState<"login" | "mfa">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [sessionId, setSessionId] = useState("");
  const [mfaMethod, setMfaMethod] = useState("totp");
  const [mfaCode, setMfaCode] = useState("");
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const { data } = await authAPI.login({ email, password });
      if (data.require_mfa) {
        setSessionId(data.session_id);
        setMfaMethod(data.method);
        setStep("mfa");
        toast.success("کد احراز هویت دو مرحله‌ای ارسال شد");
      } else {
        setAuth(data.user, data.access_token, data.refresh_token, data.tenant_id);
        toast.success("ورود موفق");
        router.push("/dashboard");
      }
    } catch (err: any) {
      toast.error(err.response?.data?.error || "خطا در ورود");
    } finally {
      setLoading(false);
    }
  };

  const handleMFA = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const { data } = await authAPI.verifyMFA({ code: mfaCode, session_id: sessionId, method: mfaMethod });
      setAuth(data.user, data.access_token, data.refresh_token, data.tenant_id);
      toast.success("ورود موفق");
      router.push("/dashboard");
    } catch (err: any) {
      toast.error(err.response?.data?.error || "کد نامعتبر");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-50 dark:from-gray-950 dark:to-gray-900 p-4">
      <div className="w-full max-w-md">
        <div className="rounded-2xl border border-border bg-card p-8 shadow-xl">
          <div className="text-center mb-8">
            <div className="text-4xl mb-2">⚙️</div>
            <h1 className="text-2xl font-bold">FactoryOS</h1>
            <p className="text-sm text-muted-foreground mt-1">سیستم عامل صنعتی</p>
          </div>

          {step === "login" ? (
            <form onSubmit={handleLogin} className="space-y-4">
              <Input label="ایمیل" type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                placeholder="example@factory.com" required />
              <div className="relative">
                <Input label="رمز عبور" type={showPassword ? "text" : "password"} value={password}
                  onChange={(e) => setPassword(e.target.value)} placeholder="••••••••" required />
                <button type="button" onClick={() => setShowPassword(!showPassword)}
                  className="absolute left-3 top-[38px] text-muted-foreground">
                  {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                </button>
              </div>
              <div className="flex items-center justify-between text-sm">
                <label className="flex items-center gap-2">
                  <input type="checkbox" className="rounded border-border" /> مرا به خاطر بسپار
                </label>
                <a href="/forgot-password" className="text-primary hover:underline">فراموشی رمز</a>
              </div>
              <Button type="submit" className="w-full" loading={loading}>
                {loading ? "در حال ورود..." : "ورود"}
              </Button>
            </form>
          ) : (
            <form onSubmit={handleMFA} className="space-y-4">
              <div className="text-center">
                <p className="text-sm text-muted-foreground mb-4">
                  کد ارسال شده به {mfaMethod === "email" ? "ایمیل" : mfaMethod === "sms" ? "پیامک" : "برنامه احراز هویت"} خود را وارد کنید
                </p>
              </div>
              <Input label="کد تأیید" value={mfaCode} onChange={(e) => setMfaCode(e.target.value)}
                placeholder="۶ رقم" maxLength={6} required />
              <Button type="submit" className="w-full" loading={loading}>
                {loading ? "در حال تأیید..." : "تأیید"}
              </Button>
              <button type="button" onClick={() => setStep("login")} className="w-full text-center text-sm text-primary hover:underline">
                بازگشت
              </button>
            </form>
          )}

          <div className="mt-6 text-center text-xs text-muted-foreground">
            &copy; 2026 FactoryOS. All rights reserved.
          </div>
        </div>
      </div>
    </div>
  );
}
''')

write('src/app/(public)/layout.tsx', '''export default function PublicLayout({ children }: { children: React.ReactNode }) {
  return <>{children}</>;
}
''')

# ================================================================
# Auth middleware (protect routes)
# ================================================================
write('src/middleware.ts', '''import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

export function middleware(request: NextRequest) {
  const token = request.cookies.get("access_token")?.value;
  const { pathname } = request.nextUrl;

  const publicPaths = ["/login", "/forgot-password", "/reset-password"];
  if (publicPaths.some((p) => pathname.startsWith(p))) {
    return NextResponse.next();
  }

  if (!token && pathname !== "/login") {
    return NextResponse.redirect(new URL("/login", request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico).*)"],
};
''')

# ================================================================
# Main Pages
# ================================================================

# Dashboard
write('src/app/dashboard/page.tsx', '''"use client";
import { useQuery } from "@tanstack/react-query";
import { dashboardAPI } from "@/lib/api";
import { MetricsCard } from "@/components/ui/metrics-card";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { AppShell } from "@/components/layout/app-shell";
import { StatusBadge } from "@/components/ui/badge";
import { formatDate } from "@/lib/utils";
import {
  Factory, Users, Activity, AlertTriangle, ShieldAlert, Cpu, HardDrive, Network,
  Wifi, Server, Key, Database, Clock, CheckCircle, XCircle, ArrowUpRight,
} from "lucide-react";

export default function DashboardPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["super-admin-dashboard"],
    queryFn: () => dashboardAPI.superAdmin().then((r) => r.data),
  });

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">داشبورد مدیریت</h1>
            <p className="text-sm text-muted-foreground">خلاصه وضعیت سیستم</p>
          </div>
          <div className="flex items-center gap-2 text-sm text-muted-foreground">
            <Clock className="h-4 w-4" />
            <span>به‌روزرسانی خودکار هر ۳۰ ثانیه</span>
          </div>
        </div>

        {/* Metrics Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <MetricsCard
            title="کارخانه‌ها"
            value={data?.factories?.total || 0}
            icon={<Factory className="h-5 w-5" />}
            description={`${data?.factories?.active || 0} فعال`}
          />
          <MetricsCard
            title="کاربران"
            value={data?.users?.total || 0}
            icon={<Users className="h-5 w-5" />}
            description={`${data?.users?.online || 0} آنلاین`}
          />
          <MetricsCard
            title="ورود امروز"
            value={data?.auth?.logins_24h || 0}
            icon={<Activity className="h-5 w-5" />}
          />
          <MetricsCard
            title="خطاهای بررسی نشده"
            value={data?.errors?.total_unresolved || 0}
            icon={<AlertTriangle className="h-5 w-5" />}
            trend={data?.errors?.count_24h || 0}
          />
        </div>

        {/* Two-column layout */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Recent Activity */}
          <Card>
            <CardHeader>
              <CardTitle>آخرین فعالیت‌ها</CardTitle>
            </CardHeader>
            <CardContent>
              {isLoading ? (
                Array.from({ length: 5 }).map((_, i) => (
                  <div key={i} className="flex items-center gap-3 py-3 border-b border-border last:border-0">
                    <div className="skeleton h-8 w-8 rounded-full" />
                    <div className="flex-1 space-y-1">
                      <div className="skeleton h-4 w-48" />
                      <div className="skeleton h-3 w-24" />
                    </div>
                  </div>
                ))
              ) : (
                <div className="divide-y divide-border">
                  {data?.recent_activities?.map((activity: any) => (
                    <div key={activity.id} className="flex items-center gap-3 py-3">
                      <div className="h-8 w-8 rounded-full bg-primary/10 flex items-center justify-center text-primary">
                        <Activity className="h-4 w-4" />
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="text-sm truncate">{activity.action}</p>
                        <p className="text-xs text-muted-foreground">
                          {activity.user} {activity.tenant && `• ${activity.tenant}`} • {formatDate(activity.created_at)}
                        </p>
                      </div>
                    </div>
                  ))}
                  {(!data?.recent_activities || data.recent_activities.length === 0) && (
                    <p className="text-sm text-muted-foreground py-4 text-center">فعالیتی ثبت نشده</p>
                  )}
                </div>
              )}
            </CardContent>
          </Card>

          {/* Health Status */}
          <Card>
            <CardHeader>
              <CardTitle>وضعیت سرویس‌ها</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {data?.health && Object.entries(data.health).length > 0 ? (
                  Object.entries(data.health).map(([service, info]: [string, any]) => (
                    <div key={service} className="flex items-center justify-between py-2 border-b border-border last:border-0">
                      <div className="flex items-center gap-2">
                        {info.status === "ok" || info.status === "healthy" ? (
                          <CheckCircle className="h-4 w-4 text-green-600" />
                        ) : (
                          <XCircle className="h-4 w-4 text-red-600" />
                        )}
                        <span className="text-sm">{service}</span>
                      </div>
                      <span className="text-xs text-muted-foreground">{info.latency_ms}ms</span>
                    </div>
                  ))
                ) : (
                  <div className="space-y-3">
                    {[["API Gateway", "ok", 45], ["Django App", "ok", 12], ["PostgreSQL", "ok", 3], ["Redis", "ok", 1], ["Queue", "ok", 0]].map(([name, status, ms]) => (
                      <div key={name as string} className="flex items-center justify-between py-2 border-b border-border last:border-0">
                        <div className="flex items-center gap-2">
                          <CheckCircle className="h-4 w-4 text-green-600" />
                          <span className="text-sm">{name}</span>
                        </div>
                        <span className="text-xs text-muted-foreground">{ms}ms</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* License Status */}
          <Card>
            <CardHeader>
              <CardTitle>لایسنس‌ها</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {data?.licenses?.by_plan && Object.entries(data.licenses.by_plan).map(([plan, count]: [string, any]) => (
                  <div key={plan} className="flex items-center justify-between py-2 border-b border-border last:border-0">
                    <span className="text-sm">{plan}</span>
                    <StatusBadge status="active" />
                  </div>
                ))}
                {(!data?.licenses?.by_plan || Object.keys(data.licenses.by_plan).length === 0) && (
                  <p className="text-sm text-muted-foreground text-center py-4">لایسنس فعالی وجود ندارد</p>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Quick Actions */}
          <Card>
            <CardHeader>
              <CardTitle>دسترسی سریع</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 gap-3">
                {[
                  { label: "کارخانه جدید", icon: Factory, href: "/factories/new", color: "bg-blue-500" },
                  { label: "کاربر جدید", icon: Users, href: "/users/new", color: "bg-green-500" },
                  { label: "بک‌آپ دستی", icon: Database, href: "/backup", color: "bg-purple-500" },
                  { label: "گزارش خطاها", icon: AlertTriangle, href: "/errors", color: "bg-orange-500" },
                ].map((item) => {
                  const Icon = item.icon;
                  return (
                    <a key={item.href} href={item.href}
                      className="flex items-center gap-3 rounded-xl border border-border p-4 hover:bg-muted transition-colors">
                      <div className={`h-10 w-10 rounded-lg ${item.color} flex items-center justify-center text-white`}>
                        <Icon className="h-5 w-5" />
                      </div>
                      <span className="text-sm font-medium">{item.label}</span>
                    </a>
                  );
                })}
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
''')

# Factories page
write('src/app/factories/page.tsx', '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { tenantsAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Plus, Factory } from "lucide-react";

export default function FactoriesPage() {
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["tenants", search],
    queryFn: () => tenantsAPI.list({ search }).then((r) => r.data),
  });

  const factories = data?.data || data || [];

  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">مدیریت کارخانه‌ها</h1>

        <DataTable
          data={Array.isArray(factories) ? factories : []}
          loading={isLoading}
          searchPlaceholder="جستجوی کارخانه..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/factories/${item.id}`}
          actions={
            <Button onClick={() => window.location.href = "/factories/new"}>
              <Plus className="h-4 w-4" /> کارخانه جدید
            </Button>
          }
          columns={[
            { key: "name", title: "نام", render: (item) => (
              <div className="flex items-center gap-2">
                <Factory className="h-4 w-4 text-muted-foreground" />
                <span className="font-medium">{item.name}</span>
              </div>
            )},
            { key: "code", title: "کد" },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "user_count", title: "کاربران" },
            { key: "created_at", title: "تاریخ ایجاد", render: (item) => new Date(item.created_at).toLocaleDateString("fa-IR") },
          ]}
        />
      </div>
    </AppShell>
  );
}
''')

# Users page
write('src/app/users/page.tsx', '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { usersAPI } from "@/lib/api";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Plus, User } from "lucide-react";

export default function UsersPage() {
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["users", search],
    queryFn: () => usersAPI.list({ search }).then((r) => r.data),
  });

  const users = data?.data || data || [];

  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">مدیریت کاربران</h1>

        <DataTable
          data={Array.isArray(users) ? users : []}
          loading={isLoading}
          searchPlaceholder="جستجوی کاربر..."
          onSearch={setSearch}
          onRowClick={(item) => window.location.href = `/users/${item.id}`}
          actions={
            <Button onClick={() => window.location.href = "/users/new"}>
              <Plus className="h-4 w-4" /> کاربر جدید
            </Button>
          }
          columns={[
            { key: "full_name", title: "نام", render: (item) => (
              <div className="flex items-center gap-2">
                <div className="h-8 w-8 rounded-full bg-primary/10 flex items-center justify-center text-primary text-sm font-bold">
                  {item.full_name?.charAt(0) || "U"}
                </div>
                <div>
                  <p className="font-medium">{item.full_name}</p>
                  <p className="text-xs text-muted-foreground">{item.email}</p>
                </div>
              </div>
            )},
            { key: "role_name", title: "نقش" },
            { key: "is_locked", title: "وضعیت", render: (item) => (
              item.is_locked ? <StatusBadge status="locked" /> : <StatusBadge status={item.is_active ? "active" : "inactive"} />
            )},
            { key: "mfa_enabled", title: "۲FA", render: (item) => item.mfa_enabled ? "✅" : "❌" },
            { key: "last_login", title: "آخرین ورود", render: (item) => item.last_login ? new Date(item.last_login).toLocaleDateString("fa-IR") : "-" },
          ]}
        />
      </div>
    </AppShell>
  );
}
''')

# Roles page
write('src/app/roles/page.tsx', '''"use client";
import { useQuery, useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { rolesAPI, permissionsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { StatusBadge } from "@/components/ui/badge";
import { toast } from "react-hot-toast";
import { Shield, Check, X, ChevronLeft } from "lucide-react";

export default function RolesPage() {
  const [selectedRole, setSelectedRole] = useState<any>(null);

  const { data: roles, isLoading } = useQuery({
    queryKey: ["roles"],
    queryFn: () => rolesAPI.list().then((r) => r.data?.data || r.data || []),
  });

  const { data: permGroups } = useQuery({
    queryKey: ["permission-groups"],
    queryFn: () => permissionsAPI.groups().then((r) => r.data),
  });

  const { data: rolePermissions } = useQuery({
    queryKey: ["role-permissions", selectedRole?.id],
    queryFn: () => rolesAPI.permissions(selectedRole.id).then((r) => r.data),
    enabled: !!selectedRole,
  });

  const updatePerms = useMutation({
    mutationFn: (data: any) => rolesAPI.updatePermissions(selectedRole.id, data),
    onSuccess: () => { toast.success("مجوزها ذخیره شد"); },
  });

  const roleList = Array.isArray(roles) ? roles : [];

  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">نقش‌ها و مجوزها</h1>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Role List */}
          <Card className="lg:col-span-1">
            <CardHeader>
              <CardTitle>نقش‌ها</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-1">
                {roleList.map((role: any) => (
                  <button key={role.id}
                    onClick={() => setSelectedRole(role)}
                    className={`w-full flex items-center gap-3 rounded-lg px-3 py-2.5 text-right text-sm transition-colors ${
                      selectedRole?.id === role.id ? "bg-primary/10 text-primary" : "hover:bg-muted"
                    }`}>
                    <Shield className="h-4 w-4 shrink-0" />
                    <div className="flex-1 min-w-0">
                      <p className="font-medium truncate">{role.name}</p>
                      <p className="text-xs text-muted-foreground">{role.user_count || 0} کاربر</p>
                    </div>
                    <ChevronLeft className="h-4 w-4 opacity-50" />
                  </button>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Permission Matrix */}
          <Card className="lg:col-span-2">
            <CardHeader>
              <CardTitle>
                {selectedRole ? `مجوزهای ${selectedRole.name}` : "یک نقش را انتخاب کنید"}
              </CardTitle>
            </CardHeader>
            <CardContent>
              {selectedRole ? (
                <div className="space-y-6">
                  {permGroups?.map((group: any) => (
                    <div key={group.group}>
                      <h4 className="text-sm font-medium text-muted-foreground mb-2">{group.group}</h4>
                      <div className="space-y-1">
                        {group.permissions.map((perm: any) => {
                          const granted = rolePermissions?.find((rp: any) => rp.code === perm.code);
                          const isGranted = granted?.is_granted ?? false;
                          return (
                            <div key={perm.code} className="flex items-center justify-between rounded-lg px-3 py-2 hover:bg-muted">
                              <div>
                                <p className="text-sm">{perm.name}</p>
                                <p className="text-xs text-muted-foreground">{perm.code}</p>
                              </div>
                              <button
                                onClick={() => {
                                  const current = rolePermissions || [];
                                  const existing = current.find((rp: any) => rp.code === perm.code);
                                  const newPerms = existing
                                    ? current.map((rp: any) => rp.code === perm.code ? { ...rp, is_granted: !rp.is_granted } : rp)
                                    : [...current, { code: perm.code, permission_id: perm.id, is_granted: true, is_denied: false }];
                                  // Update locally would need mutation
                                  updatePerms.mutate(newPerms);
                                }}
                                className={`h-7 w-7 rounded-md flex items-center justify-center ${
                                  isGranted ? "bg-green-100 text-green-700" : "bg-muted text-muted-foreground"
                                }`}>
                                {isGranted ? <Check className="h-4 w-4" /> : <X className="h-4 w-4" />}
                              </button>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  ))}
                  <Button onClick={() => updatePerms.mutate(rolePermissions || [])} className="mt-4">
                    ذخیره مجوزها
                  </Button>
                </div>
              ) : (
                <p className="text-muted-foreground text-center py-12">یک نقش را از لیست انتخاب کنید</p>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
''')

# Profile page
write('src/app/profile/page.tsx', '''"use client";
import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { AppShell } from "@/components/layout/app-shell";
import { useAuthStore } from "@/stores/auth-store";
import { authAPI } from "@/lib/api";
import toast from "react-hot-toast";
import { User, Shield, Key, Smartphone, History } from "lucide-react";

export default function ProfilePage() {
  const { user, setUser } = useAuthStore();
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [phone, setPhone] = useState(user?.phone || "");
  const [saving, setSaving] = useState(false);
  const [showMFA, setShowMFA] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    try {
      const { data } = await authAPI.updateProfile({ full_name: fullName, phone });
      setUser(data);
      toast.success("پروفایل به‌روزرسانی شد");
    } catch {
      toast.error("خطا در ذخیره");
    } finally {
      setSaving(false);
    }
  };

  const toggleMFA = async () => {
    try {
      if (user?.mfa_enabled) {
        await authAPI.disableMFA();
        setUser({ ...user!, mfa_enabled: false });
        toast.success("۲FA غیرفعال شد");
      } else {
        const { data } = await authAPI.setupMFA("totp");
        setShowMFA(true);
        toast.success("کد QR نمایش داده شد");
      }
    } catch {
      toast.error("خطا");
    }
  };

  return (
    <AppShell>
      <div className="max-w-2xl mx-auto space-y-6">
        <h1 className="text-2xl font-bold">پروفایل</h1>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><User className="h-5 w-5" /> اطلاعات شخصی</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center gap-4 mb-6">
              <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center text-primary text-2xl font-bold">
                {user?.full_name?.charAt(0) || "U"}
              </div>
              <div>
                <p className="text-lg font-medium">{user?.full_name}</p>
                <p className="text-sm text-muted-foreground">{user?.email}</p>
              </div>
            </div>
            <Input label="نام و نام خانوادگی" value={fullName} onChange={(e) => setFullName(e.target.value)} />
            <Input label="تلفن همراه" value={phone} onChange={(e) => setPhone(e.target.value)} />
            <Button onClick={handleSave} loading={saving}>ذخیره تغییرات</Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><Shield className="h-5 w-5" /> امنیت</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium">احراز هویت دو مرحله‌ای</p>
                <p className="text-sm text-muted-foreground">با فعال‌سازی، امنیت حساب شما افزایش می‌یابد</p>
              </div>
              <Button variant={user?.mfa_enabled ? "danger" : "primary"} onClick={toggleMFA}>
                {user?.mfa_enabled ? "غیرفعال کردن" : "فعال کردن"}
              </Button>
            </div>
            <hr className="border-border" />
            <div className="flex items-center justify-between">
              <div>
                <p className="font-medium">تغییر رمز عبور</p>
                <p className="text-sm text-muted-foreground">توصیه می‌شود هر ۹۰ روز تغییر دهید</p>
              </div>
              <Button variant="outline">تغییر رمز</Button>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2"><History className="h-5 w-5" /> آخرین فعالیت‌ها</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {[
                { action: "ورود به سیستم", date: "۱۴۰۵/۰۵/۰۸ ۱۴:۳۲", ip: "10.0.0.1" },
                { action: "تغییر رمز عبور", date: "۱۴۰۵/۰۵/۰۱ ۱۰:۱۵", ip: "10.0.0.1" },
                { action: "فعال‌سازی ۲FA", date: "۱۴۰۵/۰۴/۲۵ ۰۹:۰۰", ip: "10.0.0.1" },
              ].map((item, i) => (
                <div key={i} className="flex items-center justify-between py-2 border-b border-border last:border-0">
                  <p className="text-sm">{item.action}</p>
                  <div className="text-left">
                    <p className="text-sm text-muted-foreground">{item.date}</p>
                    <p className="text-xs text-muted-foreground">IP: {item.ip}</p>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
''')

# Factories: detail
write('src/app/factories/[id]/page.tsx', '''"use client";
import { useQuery } from "@tanstack/react-query";
import { useParams } from "next/navigation";
import { tenantsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Factory, Users, Calendar, Globe, HardDrive, Activity } from "lucide-react";

export default function FactoryDetailPage() {
  const { id } = useParams();
  const { data: factory, isLoading } = useQuery({
    queryKey: ["tenant", id],
    queryFn: () => tenantsAPI.detail(id as string).then((r) => r.data),
  });

  if (isLoading) {
    return (
      <AppShell>
        <div className="space-y-6">
          <div className="skeleton h-8 w-48" />
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {Array.from({ length: 3 }).map((_, i) => <div key={i} className="skeleton h-48 rounded-xl" />)}
          </div>
        </div>
      </AppShell>
    );
  }

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Factory className="h-8 w-8 text-primary" />
            <div>
              <h1 className="text-2xl font-bold">{factory?.name}</h1>
              <p className="text-sm text-muted-foreground">{factory?.code} • {factory?.industry_type}</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <StatusBadge status={factory?.status} />
            <Button variant="outline">ویرایش</Button>
            <Button variant="danger">تعلیق</Button>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <Card>
            <CardHeader><CardTitle>اطلاعات</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">دامنه</span><span className="text-sm">{factory?.domain || "-"}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">شناسه</span><span className="text-sm">{factory?.slug}</span></div>
              <div className="flex justify-between"><span className="text-sm text-muted-foreground">تاریخ ایجاد</span><span className="text-sm">{factory?.created_at ? new Date(factory.created_at).toLocaleDateString("fa-IR") : "-"}</span></div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle>ماژول‌ها</CardTitle></CardHeader>
            <CardContent>
              <div className="space-y-2">
                {[
                  { name: "داشبورد", active: true },
                  { name: "کاربران", active: true },
                  { name: "گزارشات", active: true },
                  { name: "هوش مصنوعی", active: false },
                  { name: "PLC", active: false },
                ].map((mod) => (
                  <div key={mod.name} className="flex items-center justify-between py-1">
                    <span className="text-sm">{mod.name}</span>
                    <span className={`h-2 w-2 rounded-full ${mod.active ? "bg-green-500" : "bg-gray-300"}`} />
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle>لایسنس</CardTitle></CardHeader>
            <CardContent className="space-y-3">
              <p className="text-sm">پلن: طلایی</p>
              <p className="text-sm">انقضا: ۱۴۰۶/۰۱/۰۱</p>
              <p className="text-sm">وضعیت: <StatusBadge status="active" /></p>
              <Button variant="outline" size="sm">تمدید</Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </AppShell>
  );
}
''')

# Settings page
write('src/app/settings/page.tsx', '''"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { useState } from "react";
import toast from "react-hot-toast";
import { Settings, Palette, Globe, Bell, Shield, Mail, Smartphone } from "lucide-react";

export default function SettingsPage() {
  const [saving, setSaving] = useState(false);

  const handleSave = () => {
    setSaving(true);
    setTimeout(() => {
      toast.success("تنظیمات ذخیره شد");
      setSaving(false);
    }, 500);
  };

  return (
    <AppShell>
      <div className="max-w-3xl mx-auto space-y-6">
        <h1 className="text-2xl font-bold">تنظیمات سیستم</h1>

        <Card>
          <CardHeader><CardTitle className="flex items-center gap-2"><Palette className="h-5 w-5" /> تنظیمات ظاهری</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <Input label="رنگ اصلی" defaultValue="#1976D2" type="color" className="h-10" />
              <Input label="رنگ ثانویه" defaultValue="#FB8C00" type="color" className="h-10" />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <Input label="لوگو" type="file" />
              <Input label="فاوآیکون" type="file" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle className="flex items-center gap-2"><Globe className="h-5 w-5" /> محلی‌سازی</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <Input label="زبان" defaultValue="فارسی" />
              <Input label="منطقه زمانی" defaultValue="Asia/Tehran" />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <Input label="واحد پول" defaultValue="IRR" />
              <Input label="فرمت تاریخ" defaultValue="YYYY/MM/DD" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader><CardTitle className="flex items-center gap-2"><Mail className="h-5 w-5" /> تنظیمات ایمیل</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <Input label="SMTP Host" defaultValue="smtp.example.com" />
              <Input label="SMTP Port" defaultValue="587" />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <Input label="کاربر" defaultValue="noreply@factoryos.com" type="email" />
              <Input label="رمز عبور" defaultValue="••••••" type="password" />
            </div>
          </CardContent>
        </Card>

        <div className="flex justify-end">
          <Button onClick={handleSave} loading={saving} className="w-32">ذخیره تنظیمات</Button>
        </div>
      </div>
    </AppShell>
  );
}
''')

# Backup page
write('src/app/backup/page.tsx', '''"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { DataTable } from "@/components/ui/data-table";
import { AppShell } from "@/components/layout/app-shell";
import { Archive as BackupIcon, Play, RotateCcw, Settings } from "lucide-react";

export default function BackupPage() {
  const backups = [
    { date: "۱۴۰۵/۰۵/۰۸ ۰۳:۰۰", type: "کامل", size: "۲۵۳MB", status: "completed" },
    { date: "۱۴۰۵/۰۵/۰۷ ۱۴:۰۰", type: "افزایشی", size: "۱۲MB", status: "completed" },
    { date: "۱۴۰۵/۰۵/۰۷ ۰۳:۰۰", type: "کامل", size: "۲۴۸MB", status: "failed" },
    { date: "۱۴۰۵/۰۵/۰۶ ۰۳:۰۰", type: "کامل", size: "۲۵۰MB", status: "completed" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">مرکز بک‌آپ</h1>
          <div className="flex items-center gap-2">
            <Button><Play className="h-4 w-4" /> بک‌آپ دستی</Button>
            <Button variant="outline"><Settings className="h-4 w-4" /> تنظیمات</Button>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Card><CardHeader><CardTitle>آخرین بک‌آپ</CardTitle></CardHeader>
            <CardContent><p className="text-2xl font-bold text-green-600">۱۴۰۵/۰۵/۰۸</p></CardContent></Card>
          <Card><CardHeader><CardTitle>تعداد بک‌آپ‌ها</CardTitle></CardHeader>
            <CardContent><p className="text-2xl font-bold">۱۲</p></CardContent></Card>
          <Card><CardHeader><CardTitle>فضای مصرفی</CardTitle></CardHeader>
            <CardContent><p className="text-2xl font-bold">۱.۲GB</p></CardContent></Card>
        </div>

        <Card>
          <CardHeader><CardTitle>تاریخچه بک‌آپ‌ها</CardTitle></CardHeader>
          <CardContent>
            <DataTable
              data={backups}
              columns={[
                { key: "date", title: "تاریخ" },
                { key: "type", title: "نوع" },
                { key: "size", title: "حجم" },
                { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
                { key: "actions", title: "عملیات", render: () => (
                  <div className="flex items-center gap-2">
                    <Button size="sm" variant="ghost"><RotateCcw className="h-4 w-4" /></Button>
                  </div>
                )},
              ]}
            />
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
''')

# Errors page
write('src/app/errors/page.tsx', '''"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { StatusBadge } from "@/components/ui/badge";
import { DataTable } from "@/components/ui/data-table";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { AlertTriangle, CheckCircle, UserCheck } from "lucide-react";

export default function ErrorsPage() {
  const errors = [
    { type: "ValueError", message: "division by zero", count: 42, last_seen: "۱۴:۳۵", status: "unresolved", severity: "critical", assignee: "محمدی" },
    { type: "TypeError", message: "Cannot read property", count: 18, last_seen: "۱۴:۲۰", status: "in_progress", severity: "high", assignee: "احمدی" },
    { type: "Timeout", message: "Connection timeout", count: 7, last_seen: "۱۳:۴۵", status: "resolved", severity: "medium", assignee: "سیستمی" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">مرکز خطاها</h1>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Card><CardHeader><CardTitle>بررسی نشده</CardTitle></CardHeader><CardContent><p className="text-2xl font-bold text-red-600">۱۲</p></CardContent></Card>
          <Card><CardHeader><CardTitle>در حال بررسی</CardTitle></CardHeader><CardContent><p className="text-2xl font-bold text-yellow-600">۴</p></CardContent></Card>
          <Card><CardHeader><CardTitle>رفع شده امروز</CardTitle></CardHeader><CardContent><p className="text-2xl font-bold text-green-600">۳</p></CardContent></Card>
        </div>

        <Card>
          <CardHeader><CardTitle>خطاها</CardTitle></CardHeader>
          <CardContent>
            <DataTable
              data={errors}
              columns={[
                { key: "type", title: "نوع خطا", render: (item) => (
                  <div className="flex items-center gap-2">
                    <AlertTriangle className={`h-4 w-4 ${item.severity === "critical" ? "text-red-500" : "text-yellow-500"}`} />
                    <span className="font-medium">{item.type}</span>
                  </div>
                )},
                { key: "message", title: "پیام" },
                { key: "count", title: "تعداد" },
                { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
                { key: "assignee", title: "ارجاع شده به" },
                { key: "actions", title: "عملیات", render: () => (
                  <div className="flex items-center gap-1">
                    <Button size="sm" variant="ghost"><CheckCircle className="h-4 w-4" /></Button>
                    <Button size="sm" variant="ghost"><UserCheck className="h-4 w-4" /></Button>
                  </div>
                )},
              ]}
            />
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
''')

# Logs page
write('src/app/logs/page.tsx', '''"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { StatusBadge } from "@/components/ui/badge";
import { ScrollText, Download, Archive } from "lucide-react";

export default function LogsPage() {
  const logs = [
    { time: "۱۴:۳۲", level: "critical", category: "امنیت", message: "۵ لاگین ناموفق", user: "admin", ip: "10.0.0.1" },
    { time: "۱۴:۳۰", level: "warning", category: "خطا", message: "اتصال دیتابیس", user: "system", ip: "-" },
    { time: "۱۴:۲۸", level: "info", category: "فعالیت", message: "کاربر جدید ثبت شد", user: "manager", ip: "10.0.0.5" },
    { time: "۱۴:۲۵", level: "error", category: "API", message: "Rate limit exceeded", user: "api_key", ip: "185.12.34.56" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">مرکز لاگ‌ها</h1>
          <div className="flex items-center gap-2">
            <Button variant="outline"><Download className="h-4 w-4" /> خروجی</Button>
            <Button variant="outline"><Archive className="h-4 w-4" /> آرشیو</Button>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <Input placeholder="جستجوی لاگ..." className="max-w-sm" />
          <select className="h-10 rounded-lg border border-border bg-background px-3 text-sm">
            <option>همه سطوح</option><option>بحرانی</option><option>خطا</option><option>هشدار</option><option>اطلاعات</option>
          </select>
          <select className="h-10 rounded-lg border border-border bg-background px-3 text-sm">
            <option>همه دسته‌ها</option><option>امنیت</option><option>فعالیت</option><option>API</option>
          </select>
        </div>

        <Card>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-border bg-muted/50">
                    <th className="px-4 py-3 text-right text-sm font-medium">زمان</th>
                    <th className="px-4 py-3 text-right text-sm font-medium">سطح</th>
                    <th className="px-4 py-3 text-right text-sm font-medium">دسته</th>
                    <th className="px-4 py-3 text-right text-sm font-medium">پیام</th>
                    <th className="px-4 py-3 text-right text-sm font-medium">کاربر</th>
                    <th className="px-4 py-3 text-right text-sm font-medium">IP</th>
                  </tr>
                </thead>
                <tbody>
                  {logs.map((log, i) => (
                    <tr key={i} className="border-b border-border hover:bg-muted/30">
                      <td className="px-4 py-3 text-sm">{log.time}</td>
                      <td className="px-4 py-3"><StatusBadge status={log.level === "critical" ? "suspended" : log.level === "warning" ? "pending" : "active"} /></td>
                      <td className="px-4 py-3 text-sm">{log.category}</td>
                      <td className="px-4 py-3 text-sm">{log.message}</td>
                      <td className="px-4 py-3 text-sm">{log.user}</td>
                      <td className="px-4 py-3 text-sm font-mono">{log.ip}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
''')

# Support page
write('src/app/support/page.tsx', '''"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Headphones, Plus, BookOpen, Megaphone } from "lucide-react";

export default function SupportPage() {
  const tickets = [
    { id: "TKT-001", title: "مشکل در ورود به سیستم", status: "open", priority: "high", date: "۱۴۰۵/۰۵/۰۸" },
    { id: "TKT-002", title: "درخواست افزایش فضای ذخیره", status: "in_progress", priority: "medium", date: "۱۴۰۵/۰۵/۰۷" },
    { id: "TKT-003", title: "گزارش باگ در داشبورد", status: "resolved", priority: "low", date: "۱۴۰۵/۰۵/۰۶" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">پشتیبانی</h1>
          <Button><Plus className="h-4 w-4" /> تیکت جدید</Button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle className="flex items-center gap-2"><Headphones className="h-5 w-5" /> تیکت‌ها</CardTitle></CardHeader>
            <CardContent>
              <div className="space-y-2">
                {tickets.map((ticket) => (
                  <div key={ticket.id} className="flex items-center justify-between rounded-lg border border-border p-3 hover:bg-muted cursor-pointer">
                    <div>
                      <p className="text-sm font-medium">{ticket.title}</p>
                      <p className="text-xs text-muted-foreground">{ticket.id} • {ticket.date}</p>
                    </div>
                    <StatusBadge status={ticket.status} />
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <div className="space-y-6">
            <Card>
              <CardHeader><CardTitle className="flex items-center gap-2"><BookOpen className="h-5 w-5" /> دانشنامه</CardTitle></CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {["راهنمای شروع سریع", "تنظیمات امنیتی", "مدیریت کاربران", "اتصال به API"].map((article) => (
                    <div key={article} className="flex items-center justify-between rounded-lg border border-border p-3 hover:bg-muted cursor-pointer">
                      <span className="text-sm">{article}</span>
                      <span className="text-xs text-muted-foreground">۱۸ بازدید</span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader><CardTitle className="flex items-center gap-2"><Megaphone className="h-5 w-5" /> اعلان‌ها</CardTitle></CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {["به‌روزرسانی نسخه ۲.۰ به زودی", "برنامه نگهداری هفتگی یکشنبه"].map((ann) => (
                    <div key={ann} className="rounded-lg border border-border p-3">
                      <p className="text-sm">{ann}</p>
                      <p className="text-xs text-muted-foreground mt-1">۱۴۰۵/۰۵/۰۸</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
''')

# Monitoring page
write('src/app/monitoring/page.tsx', '''"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { AppShell } from "@/components/layout/app-shell";
import { StatusBadge } from "@/components/ui/badge";
import { Activity, Cpu, HardDrive, Wifi, Server, CheckCircle, XCircle } from "lucide-react";

export default function MonitoringPage() {
  const services = [
    { name: "API Gateway", status: "ok", latency: "۴۵ms", uptime: "۹۹.۹۷٪" },
    { name: "وب سرور", status: "ok", latency: "۱۲ms", uptime: "۹۹.۹۹٪" },
    { name: "دیتابیس", status: "ok", latency: "۳ms", uptime: "۱۰۰٪" },
    { name: "Cache", status: "ok", latency: "۱ms", uptime: "۹۹.۹۹٪" },
    { name: "صف", status: "ok", latency: "۰ms", uptime: "۹۹.۹۵٪" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">مانیتورینگ</h1>
          <div className="flex items-center gap-2 text-sm">
            <span className="h-2 w-2 rounded-full bg-green-500 animate-pulse" />
            <span className="text-muted-foreground">Live</span>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {[
            { label: "CPU", value: "۴۵٪", icon: Cpu, color: "text-blue-500" },
            { label: "RAM", value: "۶۲٪", icon: HardDrive, color: "text-purple-500" },
            { label: "Disk", value: "۲۸٪", icon: Wifi, color: "text-green-500" },
            { label: "Network", value: "۱۲٪", icon: Activity, color: "text-orange-500" },
          ].map((metric) => (
            <Card key={metric.label}>
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <metric.icon className={`h-8 w-8 ${metric.color}`} />
                  <span className="text-2xl font-bold">{metric.value}</span>
                </div>
                <p className="text-sm text-muted-foreground mt-2">{metric.label}</p>
              </CardContent>
            </Card>
          ))}
        </div>

        <Card>
          <CardHeader><CardTitle>وضعیت سرویس‌ها</CardTitle></CardHeader>
          <CardContent>
            <div className="space-y-3">
              {services.map((svc) => (
                <div key={svc.name} className="flex items-center justify-between py-3 border-b border-border last:border-0">
                  <div className="flex items-center gap-3">
                    {svc.status === "ok" ? <CheckCircle className="h-5 w-5 text-green-600" /> : <XCircle className="h-5 w-5 text-red-600" />}
                    <div>
                      <p className="text-sm font-medium">{svc.name}</p>
                      <p className="text-xs text-muted-foreground">Uptime: {svc.uptime}</p>
                    </div>
                  </div>
                  <span className="text-sm text-muted-foreground">{svc.latency}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
''')

# Permissions page
write('src/app/permissions/page.tsx', '''"use client";
import { useQuery } from "@tanstack/react-query";
import { permissionsAPI } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { AppShell } from "@/components/layout/app-shell";
import { Key } from "lucide-react";

export default function PermissionsPage() {
  const { data: groups } = useQuery({
    queryKey: ["permission-groups"],
    queryFn: () => permissionsAPI.groups().then((r) => r.data),
  });

  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">مجوزهای سیستم</h1>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {(groups || []).map((group: any) => (
            <Card key={group.group}>
              <CardHeader><CardTitle className="flex items-center gap-2"><Key className="h-5 w-5" /> {group.group}</CardTitle></CardHeader>
              <CardContent>
                <div className="space-y-1">
                  {group.permissions.map((perm: any) => (
                    <div key={perm.code} className="flex items-center justify-between py-1.5">
                      <span className="text-sm">{perm.name}</span>
                      <code className="text-xs text-muted-foreground">{perm.code}</code>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
''')

# API Manager page
write('src/app/api-manager/page.tsx', '''"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { DataTable } from "@/components/ui/data-table";
import { StatusBadge } from "@/components/ui/badge";
import { AppShell } from "@/components/layout/app-shell";
import { Workflow, Plus, Key, Ban } from "lucide-react";

export default function ApiManagerPage() {
  const apiKeys = [
    { name: "تولید", prefix: "fos_a1b2...", scopes: "factory:read, user:read", rate: "۱۰۰۰/min", status: "active" },
    { name: "توسعه", prefix: "fos_c3d4...", scopes: "*", rate: "۵۰۰۰/min", status: "active" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">مدیریت API</h1>
          <Button><Plus className="h-4 w-4" /> کلید جدید</Button>
        </div>

        <Card>
          <CardHeader><CardTitle>کلیدهای API</CardTitle></CardHeader>
          <CardContent>
            <DataTable
              data={apiKeys}
              columns={[
                { key: "name", title: "نام" },
                { key: "prefix", title: "کلید" },
                { key: "scopes", title: "دسترسی‌ها" },
                { key: "rate", title: "محدودیت" },
                { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
                { key: "actions", title: "عملیات", render: () => (
                  <Button size="sm" variant="ghost"><Ban className="h-4 w-4 text-red-500" /></Button>
                )},
              ]}
            />
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
''')

# Security page
write('src/app/security/page.tsx', '''"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { ShieldCheck, Key, Globe, Fingerprint, Lock } from "lucide-react";

export default function SecurityPage() {
  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">مرکز امنیت</h1>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Card>
            <CardHeader><CardTitle className="flex items-center gap-2"><Lock className="h-5 w-5" /> خط مشی رمز عبور</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              {[
                { label: "حداقل طول", value: "۸" },
                { label: "نیاز به حرف بزرگ", value: "بله" },
                { label: "نیاز به عدد", value: "بله" },
                { label: "نیاز به کاراکتر ویژه", value: "بله" },
                { label: "تاریخچه", value: "۵ رمز آخر" },
                { label: "اعتبار رمز", value: "۹۰ روز" },
              ].map((item) => (
                <div key={item.label} className="flex justify-between py-1">
                  <span className="text-sm">{item.label}</span>
                  <span className="text-sm font-medium">{item.value}</span>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle className="flex items-center gap-2"><Fingerprint className="h-5 w-5" /> خط مشی نشست</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              {[
                { label: "نشست هم‌زمان", value: "۳" },
                { label: "انقضای نشست", value: "۳۰ دقیقه" },
                { label: "انقضای بیکاری", value: "۱۵ دقیقه" },
                { label: "یادآوری دستگاه", value: "۳۰ روز" },
              ].map((item) => (
                <div key={item.label} className="flex justify-between py-1">
                  <span className="text-sm">{item.label}</span>
                  <span className="text-sm font-medium">{item.value}</span>
                </div>
              ))}
            </CardContent>
          </Card>
        </div>

        <Card>
          <CardHeader><CardTitle className="flex items-center gap-2"><Globe className="h-5 w-5" /> IP Whitelist</CardTitle></CardHeader>
          <CardContent>
            <div className="space-y-2">
              {["10.0.0.0/24", "192.168.1.100", "185.12.34.0/24"].map((ip) => (
                <div key={ip} className="flex items-center justify-between rounded-lg border border-border p-3">
                  <code className="text-sm">{ip}</code>
                  <Button size="sm" variant="ghost">حذف</Button>
                </div>
              ))}
              <div className="flex items-center gap-2 pt-2">
                <Input placeholder="آدرس IP..." className="max-w-xs" />
                <Button size="sm">افزودن</Button>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
''')

# Organization page
write('src/app/organization/page.tsx', '''"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { Building2, Plus, ChevronLeft, Users } from "lucide-react";

export default function OrganizationPage() {
  const units = [
    { name: "شرکت فولاد", type: "شرکت", manager: "رضا محمدی", count: 42 },
    { name: "── دپارتمان تولید", type: "دپارتمان", manager: "علی احمدی", count: 15 },
    { name: "── ── واحد A", type: "واحد", manager: "سام رضایی", count: 8 },
    { name: "── ── واحد B", type: "واحد", manager: "نیما کریمی", count: 7 },
    { name: "── دپارتمان مهندسی", type: "دپارتمان", manager: "مریم حسینی", count: 12 },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">ساختار سازمانی</h1>
          <Button><Plus className="h-4 w-4" /> واحد جدید</Button>
        </div>

        <Card>
          <CardContent className="p-0">
            <div className="divide-y divide-border">
              {units.map((unit, i) => (
                <div key={i} className="flex items-center justify-between px-6 py-4 hover:bg-muted/30 cursor-pointer">
                  <div className="flex items-center gap-3">
                    <Building2 className="h-5 w-5 text-muted-foreground" />
                    <div>
                      <p className="text-sm font-medium">{unit.name}</p>
                      <div className="flex items-center gap-3 text-xs text-muted-foreground">
                        <span>{unit.type}</span>
                        <span>مدیر: {unit.manager}</span>
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <div className="flex items-center gap-1 text-sm text-muted-foreground">
                      <Users className="h-4 w-4" />
                      {unit.count}
                    </div>
                    <ChevronLeft className="h-4 w-4 text-muted-foreground" />
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
''')

# Scheduler page
write('src/app/scheduler/page.tsx', '''"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { DataTable } from "@/components/ui/data-table";
import { AppShell } from "@/components/layout/app-shell";
import { Clock, Plus, Play, Pause } from "lucide-react";

export default function SchedulerPage() {
  const tasks = [
    { name: "بک‌آپ روزانه", cron: "0 3 * * *", last: "امروز ۰۳:۰۰", status: "active", next: "فردا ۰۳:۰۰" },
    { name: "پاک‌سازی لاگ", cron: "0 0 * * 0", last: "۲ روز پیش", status: "active", next: "۴ روز دیگر" },
    { name: "گزارش هفتگی", cron: "0 8 * * 1", last: "۶ روز پیش", status: "failed", next: "۱ روز دیگر" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">زمانبندی</h1>
          <Button><Plus className="h-4 w-4" /> وظیفه جدید</Button>
        </div>

        <Card>
          <CardHeader><CardTitle>وظایف زمانبندی شده</CardTitle></CardHeader>
          <CardContent>
            <DataTable
              data={tasks}
              columns={[
                { key: "name", title: "نام" },
                { key: "cron", title: "کرون", render: (item) => <code className="text-xs bg-muted px-2 py-1 rounded">{item.cron}</code> },
                { key: "last", title: "آخرین اجرا" },
                { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
                { key: "next", title: "اجرای بعدی" },
                { key: "actions", title: "عملیات", render: () => (
                  <div className="flex items-center gap-1">
                    <Button size="sm" variant="ghost"><Pause className="h-4 w-4" /></Button>
                  </div>
                )},
              ]}
            />
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
''')

# Notifications page
write('src/app/notifications/page.tsx', '''"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { AppShell } from "@/components/layout/app-shell";
import { Bell, CheckCheck } from "lucide-react";
import { formatDate } from "@/lib/utils";

export default function NotificationsPage() {
  const notifications = [
    { id: "1", title: "هشدار امنیتی", message: "۱۵ لاگین ناموفق در فولاد", priority: "high", created_at: new Date(), is_read: false },
    { id: "2", title: "انقضای لایسنس", message: "لایسنس پتروشیمی در ۳ روز منقضی می‌شود", priority: "medium", created_at: new Date(Date.now() - 3600000), is_read: false },
    { id: "3", title: "بک‌آپ", message: "بک‌آپ روزانه با موفقیت انجام شد", priority: "low", created_at: new Date(Date.now() - 7200000), is_read: true },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">اعلان‌ها</h1>
          <Button variant="outline"><CheckCheck className="h-4 w-4" /> علامت‌گذاری همه</Button>
        </div>

        <div className="space-y-2">
          {notifications.map((n) => (
            <Card key={n.id} className={n.is_read ? "" : "border-primary/30 bg-primary/5"}>
              <CardContent className="p-4">
                <div className="flex items-start gap-3">
                  <Bell className={`h-5 w-5 mt-0.5 ${n.priority === "high" ? "text-red-500" : n.priority === "medium" ? "text-yellow-500" : "text-blue-500"}`} />
                  <div className="flex-1">
                    <p className="text-sm font-medium">{n.title}</p>
                    <p className="text-sm text-muted-foreground">{n.message}</p>
                    <p className="text-xs text-muted-foreground mt-1">{formatDate(n.created_at)}</p>
                  </div>
                  {!n.is_read && <span className="h-2 w-2 rounded-full bg-primary" />}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
''')

# Connections page
write('src/app/connections/page.tsx', '''"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { DataTable } from "@/components/ui/data-table";
import { AppShell } from "@/components/layout/app-shell";
import { Cable, Plug, Wifi, Plus } from "lucide-react";

export default function ConnectionsPage() {
  const conns = [
    { name: "تولید MQTT", type: "MQTT", status: "active", last_test: "۱۴۰۵/۰۵/۰۸", latency: "۱۲ms" },
    { name: "API خارجی", type: "REST API", status: "active", last_test: "۱۴۰۵/۰۵/۰۸", latency: "۴۵ms" },
    { name: "S3 Storage", type: "S3", status: "inactive", last_test: "۱۴۰۵/۰۵/۰۱", latency: "-" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">مرکز اتصالات</h1>
          <Button><Plus className="h-4 w-4" /> اتصال جدید</Button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {[
            { type: "اتصال فعال", count: "۲", icon: Plug, color: "text-green-500" },
            { type: "وب‌هوک", count: "۵", icon: Wifi, color: "text-blue-500" },
            { type: "API Key", count: "۳", icon: Cable, color: "text-purple-500" },
          ].map((item) => (
            <Card key={item.type}>
              <CardContent className="p-6 flex items-center gap-3">
                <item.icon className={`h-8 w-8 ${item.color}`} />
                <div>
                  <p className="text-sm text-muted-foreground">{item.type}</p>
                  <p className="text-2xl font-bold">{item.count}</p>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>

        <Card>
          <CardHeader><CardTitle>اتصالات</CardTitle></CardHeader>
          <CardContent>
            <DataTable
              data={conns}
              columns={[
                { key: "name", title: "نام" },
                { key: "type", title: "نوع" },
                { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
                { key: "last_test", title: "آخرین تست" },
                { key: "latency", title: "تأخیر" },
                { key: "actions", title: "عملیات", render: () => <Button size="sm" variant="outline">تست</Button> },
              ]}
            />
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
''')

# Audit page
write('src/app/audit/page.tsx', '''"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { DataTable } from "@/components/ui/data-table";
import { AppShell } from "@/components/layout/app-shell";
import { ClipboardCheck } from "lucide-react";

export default function AuditPage() {
  const audits = [
    { user: "رضا محمدی", action: "ورود به سیستم", resource: "/api/auth/login/", ip: "10.0.0.1", date: "۱۴۰۵/۰۵/۰۸ ۱۴:۳۲" },
    { user: "مدیر سیستم", action: "ایجاد کاربر", resource: "/api/users/", ip: "10.0.0.1", date: "۱۴۰۵/۰۵/۰۸ ۱۴:۲۸" },
    { user: "سیستم", action: "بک‌آپ خودکار", resource: "/api/backup/", ip: "-", date: "۱۴۰۵/۰۵/۰۸ ۰۳:۰۰" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <h1 className="text-2xl font-bold">حسابرسی</h1>
        <Card>
          <CardContent>
            <DataTable
              data={audits}
              columns={[
                { key: "user", title: "کاربر" },
                { key: "action", title: "عملیات" },
                { key: "resource", title: "منبع" },
                { key: "ip", title: "IP" },
                { key: "date", title: "تاریخ" },
              ]}
            />
          </CardContent>
        </Card>
      </div>
    </AppShell>
  );
}
''')

# Licenses page
write('src/app/licenses/page.tsx', '''"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { StatusBadge } from "@/components/ui/badge";
import { DataTable } from "@/components/ui/data-table";
import { AppShell } from "@/components/layout/app-shell";
import { BadgeCheck, Plus } from "lucide-react";

export default function LicensesPage() {
  const licenses = [
    { tenant: "فولاد", plan: "طلایی", start: "۱۴۰۴/۰۱/۰۱", end: "۱۴۰۶/۰۱/۰۱", status: "active", days: "۱۵۶", users: "۴۲" },
    { tenant: "سیمان", plan: "نقره‌ای", start: "۱۴۰۴/۰۶/۱۵", end: "۱۴۰۵/۰۶/۱۵", status: "active", days: "۲۱", users: "۱۸" },
    { tenant: "پتروشیمی", plan: "طلایی", start: "۱۴۰۳/۰۱/۰۱", end: "۱۴۰۵/۰۳/۲۰", status: "grace_period", days: "۰", users: "۸۵" },
  ];

  return (
    <AppShell>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold">لایسنس‌ها</h1>
          <Button><Plus className="h-4 w-4" /> لایسنس جدید</Button>
        </div>

        <DataTable
          data={licenses}
          columns={[
            { key: "tenant", title: "کارخانه" },
            { key: "plan", title: "پلن" },
            { key: "end", title: "انقضا" },
            { key: "status", title: "وضعیت", render: (item) => <StatusBadge status={item.status} /> },
            { key: "days", title: "روز مانده" },
            { key: "users", title: "کاربران" },
            { key: "actions", title: "عملیات", render: () => <Button size="sm" variant="outline">تمدید</Button> },
          ]}
        />
      </div>
    </AppShell>
  );
}
''')

print("\n[OK] FRONTEND GENERATION COMPLETE!")
print("Total files:", len([p for p in BASE.rglob('*') if p.is_file()]))
