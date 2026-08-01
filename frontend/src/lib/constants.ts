export const MENU_ITEMS = [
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
