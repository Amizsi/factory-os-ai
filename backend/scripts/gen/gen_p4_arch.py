# FactoryOS Phase 4 Architecture Generator
# Manufacturing Execution Core (MES)

import os

BASE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(BASE, "FACTORYOS-PHASE4-ARCHITECTURE.md")

def w(s=""):
    return s + "\n"

L = w  # shorthand

lines = []

def h1(t):
    lines.append(L(f"# {t}"))

def h2(t):
    lines.append(L(f"## {t}"))

def h3(t):
    lines.append(L(f"### {t}"))

def h4(t):
    lines.append(L(f"#### {t}"))

def p(t):
    lines.append(L(t))

def b(t):
    lines.append(L(f"**{t}**"))

def ul(items):
    for item in items:
        lines.append(L(f"- {item}"))

def ol(items):
    for i, item in enumerate(items, 1):
        lines.append(L(f"{i}. {item}"))

def code_block(code, lang=""):
    lines.append(L(f"```{lang}"))
    lines.append(L(code))
    lines.append(L("```"))

def table(headers, rows):
    lines.append(L("| " + " | ".join(headers) + " |"))
    lines.append(L("|" + "|".join("---" for _ in headers) + "|"))
    for row in rows:
        lines.append(L("| " + " | ".join(str(c) for c in row) + " |"))
    lines.append(L(""))

# ============================================================
# BUILD DOCUMENT
# ============================================================

h1("FactoryOS Phase 4 — Manufacturing Execution Core (MES)")
p("")
p("**Document Version:** 1.0")
p("**Domain:** Enterprise MES / Manufacturing Operations Management")
p("**Target:** Multi-Tenant, Multi-Factory, Real-Time, Dynamic Rule-Based MES Core")
p("")
p("---")

h1("Table of Contents")
ol([
    "Manufacturing Core Architecture",
    "MES Architecture",
    "Database Design & ERD",
    "Backend Design",
    "Frontend Design",
    "UI/UX Design Language",
    "Page Design & Wireframes",
    "Organization Structure",
    "Shift Management",
    "Production Lines",
    "Machine Management",
    "Personnel Management",
    "KPI Engine",
    "Performance Engine",
    "Attendance Engine",
    "Rule Engine",
    "Scoring Engine",
    "Dashboards",
    "Reports",
    "API Design",
    "Development Standards",
    "Development Roadmap",
])
p("")

h1("1. Manufacturing Core Architecture")
p("")
p("The Manufacturing Execution Core (MEC) is the operational backbone of FactoryOS. It connects the ERP layer (orders, materials, planning) to the Automation layer (PLC, SCADA, IoT) through a unified, real-time execution platform.")
p("")
h2("1.1 High-Level Architecture")
p("")
code_block("""
┌─────────────────────────────────────────────────────────────┐
│                    ERP INTEGRATION LAYER                     │
│  (SAP, Oracle, Dynamics, Custom ERP via REST/EDI/AS2)      │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────┐
│               MANUFACTURING EXECUTION CORE                   │
│                                                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │Factory   │ │Personnel │ │Production│ │Machine   │      │
│  │Structure │ │Management│ │Execution │ │Manager   │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │Materials │ │WorkOrder │ │Quality   │ │Maintenanc│      │
│  │& Inventory│ │Manager  │ │Manager   │ │Manager   │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │Shift     │ │Attendance│ │KPI Engine│ │Scoring   │      │
│  │Manager   │ │Engine    │ │          │ │Engine    │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │RuleBased │ │Competency│ │Task      │ │Dashboards│      │
│  │Perf.     │ │Manager   │ │Manager   │ │& Reports │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                 AUTOMATION / IoT LAYER                       │
│  (PLC, SCADA, MQTT, OPC UA, Sensors, RFID, QR, Face Recog)  │
└─────────────────────────────────────────────────────────────┘
""")
p("")

h2("1.2 Layered Architecture")
p("")
ul([
    "**Presentation Layer:** React 18+ (Next.js 14), RTL Persian, Dark/Light, Micro-interactions",
    "**API Gateway Layer:** Django REST Framework + JWT + Rate Limiting",
    "**Business Logic Layer:** Service-oriented Django Apps with dynamic rules",
    "**Persistence Layer:** PostgreSQL (structured) + TimescaleDB (time-series) + Redis (cache/queue)",
    "**Integration Layer:** Celery + RabbitMQ for async processing, WebSocket for real-time",
    "**External Integration Layer:** REST/SOAP for ERP, OPC UA/MQTT for shop floor",
])
p("")

h2("1.3 Key Design Principles")
p("")
ul([
    "**Dynamic Everything:** No hardcoded logic — organization structure, shifts, rules, KPI formulas, scoring rules are all configurable via UI",
    "**Tenant Isolation:** All data partitioned by `factory_id` (Tenant), with optional cross-tenant visibility",
    "**Event-Driven:** Every action generates events → triggers rules → triggers scoring → triggers notifications",
    "**Real-Time First:** WebSocket pushes for live dashboards, attendance, alarms, machine status",
    "**Offline Resilience:** Local SQLite cache on edge devices, sync when reconnected",
    "**Granular Permissions:** Field-level, row-level, action-level permission model",
])

h1("2. MES Architecture")
p("")
h2("2.1 MES Functional Domains (ISA-95 Compliant)")
p("")
table(["ISA-95 Level", "Domain", "FactoryOS Module", "Description"], [
    ["L4", "Business Planning", "ERP Integration", "Order intake, MRP, accounting"],
    ["L3", "MES Operations", "MES Core (Phase 4)", "Production execution, tracking, dispatching"],
    ["L2", "Control", "PLC/SCADA/IoT", "Machine control, monitoring, data acquisition"],
    ["L1", "Sensing", "Sensors/Actuators", "Physical process measurement"],
    ["L0", "Physical", "Machines/Equipment", "Actual production process"],
])
p("")

h2("2.2 MES Core Modules")
p("")
table(["Module", "Responsibilities", "Integrates With"], [
    ["Factory Structure", "Org hierarchy (Company→Machine)", "All modules"],
    ["Personnel Mgmt", "Employee records, skills, certs, attendance", "HR, Shift, Scoring"],
    ["Shift Manager", "Shift patterns, assignments, swaps", "Attendance, Production"],
    ["Production Line", "Line config, capacity, targets, OEE", "Machine, Work Order"],
    ["Machine Manager", "Machine registry, status, maintenance", "PLC, IoT, Production"],
    ["Work Order", "Order creation, scheduling, tracking", "Production, Materials"],
    ["Materials & Inventory", "Raw materials, BOM, batch tracking", "Work Order, Warehouse"],
    ["Quality Manager", "Inspections, reject tracking, yield", "Production, KPI"],
    ["Maintenance Manager", "PM schedules, repairs, MTBF/MTTR", "Machine, Work Order"],
    ["Attendance Engine", "Clock-in/out, GPS, QR, late tracking", "Personnel, Shift, Scoring"],
    ["KPI Engine", "OEE, Availability, Performance, Quality, etc.", "All production modules"],
    ["Performance Engine", "Shift/line/operator performance", "KPI, Scoring"],
    ["Scoring Engine", "Point system, bonuses, penalties", "Attendance, Performance"],
    ["Rule Engine", "Dynamic rules (if-else, conditions, triggers)", "All modules"],
    ["Competency Manager", "Skills matrix, certs, training records", "Personnel, Assignment"],
    ["Task Manager", "Task creation, assignment, checklists", "Personnel, Work Order"],
])
p("")

h1("3. Database Design & ERD")
p("")
h2("3.1 Database Technology Stack")
p("")
ul([
    "**PostgreSQL 16+** — Primary relational store (structured data, transactions, JSONB for flexible config)",
    "**TimescaleDB** — Hypertables for time-series (machine telemetry, KPI history, attendance logs)",
    "**Redis** — Cache, real-time queues, session store, rate limiting",
    "**RabbitMQ** — Async message broker for Celery tasks",
])
p("")

h2("3.2 Core Tables (40+)")
p("")

h3("Organization Structure")
p("")
table(["Table", "Description", "Key Fields"], [
    ("Company", "Top-level legal entity", "id, name, code, tax_id, logo"),
    ("FactorySite", "Physical site/factory", "id, company_id, name, code, address, timezone"),
    ("Building", "Building within a site", "id, site_id, name, code, location"),
    ("Floor", "Floor within a building", "id, building_id, name, level"),
    ("Department", "Functional department", "id, site_id, name, code, type"),
    ("Section", "Sub-department", "id, department_id, name, code"),
    ("ProductionHall", "Production hall", "id, site_id, name, code, area_sqm"),
    ("ProductionLine", "Production line (core)", "id, hall_id, name, code, type, capacity, target_oee, status"),
    ("WorkCell", "Work cell / station", "id, line_id, name, code, type"),
    ("MachineGroup", "Group of machines", "id, line_id, name, code"),
    ("Machine", "Individual machine (core)", "id, group_id, line_id, name, code, brand, model, serial, year, capacity, status"),
    ("MachineSensor", "Sensor attached to machine", "id, machine_id, name, tag_id, data_type, unit"),
    ("MachineDocument", "Docs for machine", "id, machine_id, title, file, type"),
])
p("")

h3("Personnel Management")
p("")
table(["Table", "Description", "Key Fields"], [
    ("Employee", "Primary employee record", "id, site_id, code, national_id, photo, signature, phone, address, hire_date, contract_type, status"),
    ("EmployeePosition", "Employee position/job", "id, employee_id, position_type, department_id, line_id, start_date, end_date"),
    ("EmployeeSkill", "Skills matrix", "id, employee_id, skill_name, level, certified_date, expiry_date"),
    ("EmployeeCertificate", "Certifications", "id, employee_id, cert_name, issuer, date, expiry_date, file"),
    ("EmployeeEducation", "Education records", "id, employee_id, degree, field, institution, year"),
    ("EmployeeSupervisor", "Supervisor hierarchy", "id, employee_id, supervisor_id, manager_id, type"),
    ("EmployeeDocument", "HR documents", "id, employee_id, title, file, type"),
])
p("")

h3("Shift Management")
p("")
table(["Table", "Description", "Key Fields"], [
    ("ShiftType", "Type of shift pattern", "id, tenant_id, name, code, start_time, end_time, break_start, break_end, is_rotational, color"),
    ("ShiftCalendar", "Calendar/work schedule", "id, tenant_id, year, month, name, is_active"),
    ("ShiftDate", "Daily schedule entry", "id, calendar_id, date, shift_type_id, is_holiday, is_overtime, notes"),
    ("ShiftAssignment", "Person→shift→line→machine", "id, shift_date_id, employee_id, line_id, machine_id, role, is_active"),
    ("ShiftSwap", "Shift swap requests", "id, from_employee_id, to_employee_id, shift_date_id, status, approved_by"),
    ("ShiftException", "Absence/leave/mission", "id, employee_id, start_date, end_date, type, reason, status"),
])
p("")

h3("Production Management")
p("")
table(["Table", "Description", "Key Fields"], [
    ("Product", "Finished/semi-finished product", "id, tenant_id, name, code, category_id, unit, recipe_id, is_active"),
    ("ProductCategory", "Product grouping", "id, tenant_id, name, code, parent_id"),
    ("Recipe", "Production recipe", "id, tenant_id, name, code, product_id, version, is_active"),
    ("RecipeMaterial", "Materials in recipe", "id, recipe_id, material_id, quantity, unit, wastage_percent"),
    ("BOM", "Bill of Materials", "id, tenant_id, name, code, product_id, version, is_active"),
    ("BOMMaterial", "Material in BOM", "id, bom_id, material_id, quantity, unit, scrap_percent"),
    ("Material", "Raw/consumable/packaging material", "id, tenant_id, name, code, category, unit, min_stock, max_stock, supplier_ids"),
    ("MaterialBatch", "Batch tracking", "id, material_id, batch_no, production_date, expiry_date, quantity, status"),
    ("MaterialWarehouse", "Warehouse/storage", "id, tenant_id, name, code, location, manager_id"),
    ("MaterialInventory", "Stock level", "id, warehouse_id, material_id, batch_id, quantity, unit"),
])
p("")

h3("Work Orders & Production")
p("")
table(["Table", "Description", "Key Fields"], [
    ("WorkOrder", "Production order", "id, tenant_id, code, product_id, quantity, priority, line_id, machine_id, shift_date_id, operator_id, scheduled_start, scheduled_end, actual_start, actual_end, status"),
    ("WorkOrderMaterial", "Materials allocated to WO", "id, work_order_id, material_id, batch_id, quantity_planned, quantity_used, quantity_scrapped"),
    ("WorkOrderOperation", "Operation steps for WO", "id, work_order_id, step_no, operation, machine_id, duration_mins, status"),
    ("ProductionRecord", "Production output log", "id, work_order_id, machine_id, employee_id, shift_id, product_id, quantity_good, quantity_reject, quantity_scrap, start_time, end_time, duration_mins"),
    ("ProductionDowntime", "Downtime events", "id, machine_id, line_id, shift_id, start_time, end_time, duration_mins, reason_code, reason_detail, category"),
    ("QualityCheck", "Quality inspection result", "id, production_record_id, inspector_id, parameter, measured_value, target_min, target_max, result, defect_code"),
    ("DefectCode", "Defect catalog", "id, tenant_id, code, name, category, severity"),
])
p("")

h3("KPI & Performance")
p("")
table(["Table", "Description", "Key Fields"], [
    ("KPIDefinition", "KPI setup", "id, tenant_id, name, code, category, formula_expression, unit, target_value, target_direction, refresh_interval"),
    ("KPIInstance", "KPI for specific entity", "id, kpi_definition_id, entity_type, entity_id, current_value, previous_value, trend, calculated_at"),
    ("KPIHistory", "Time-series KPI values", "id, instance_id, value, calculated_at (TimescaleDB hypertable)"),
    ("KPITarget", "KPI targets per entity", "id, kpi_definition_id, entity_type, entity_id, target_value, min_value, max_value, period_start, period_end"),
    ("ScoreDefinition", "Scoring rules", "id, tenant_id, name, code, entity_type, event_type, points, is_positive, auto_apply"),
    ("ScoreTransaction", "Score ledger", "id, employee_id, score_definition_id, points, entity_type, entity_id, reason, created_at"),
    ("ScoreSummary", "Aggregated scores by period", "id, employee_id, period_start, period_end, total_score, rank, category"),
    ("RuleDefinition", "Dynamic rules (JSON AST)", "id, tenant_id, name, code, trigger_event, conditions, actions, is_active, priority"),
    ("RuleExecutionLog", "Rule execution history", "id, rule_id, trigger_event, entity_type, entity_id, matched, actions_taken, executed_at"),
])
p("")

h3("Attendance & Task")
p("")
table(["Table", "Description", "Key Fields"], [
    ("AttendanceLog", "Clock-in/out records", "id, employee_id, shift_date_id, clock_in, clock_out, method (GPS/QR/RFID/Face), lat, lng, photo_url, status"),
    ("AttendanceSummary", "Daily attendance summary", "id, employee_id, date, shift_id, clock_in, clock_out, work_hours, late_minutes, early_leave_minutes, overtime_minutes, status"),
    ("TaskDefinition", "Task template", "id, tenant_id, name, code, description, checklist_template, default_priority, default_duration"),
    ("TaskAssignment", "Assigned task to employee", "id, task_definition_id, employee_id, work_order_id, due_date, priority, status, dependencies, checklist_data"),
    ("TaskChecklist", "Checklist item completion", "id, task_assignment_id, item_name, is_required, is_completed, completed_at, completed_by"),
])
p("")

h2("3.3 ERD — Key Relationships")
p("")
code_block("""
Company 1──N FactorySite 1──N Building 1──N Floor 1──N ProductionHall
ProductionHall 1──N ProductionLine 1──N WorkCell
ProductionLine 1──N MachineGroup 1──N Machine 1──N MachineSensor

FactorySite 1──N Employee 1──N EmployeeSkill
Employee N──N ShiftDate (via ShiftAssignment)
Employee N──1 Supervisor (self-ref via EmployeeSupervisor)

ProductionLine 1──N WorkOrder N──1 Product
WorkOrder N──N Material (via WorkOrderMaterial)
Machine 1──N ProductionRecord N──1 WorkOrder
Machine 1──N ProductionDowntime
ProductionRecord 1──N QualityCheck N──1 Employee

KPIDefinition 1──N KPIInstance (entity_type + entity_id polymorphic)
KPIInstance 1──N KPIHistory (hypertable)

RuleDefinition → conditions (JSONB AST) → actions (JSONB)
ScoreDefinition 1──N ScoreTransaction N──1 Employee
ScoreSummary → Aggregated per employee/period

AttendanceLog → Employee + ShiftDate + Method
TaskAssignment → Employee + WorkOrder + Checklist
""")
p("")

h1("4. Backend Design")
p("")
h2("4.1 Django App Structure")
p("")
p("Phase 4 introduces 8 new Django apps under `apps/`:")
p("")

table(["App", "Django App Name", "Models", "Responsibilities"], [
    ("factory", "apps.factory", "Company, FactorySite, Building, Floor, ProductionHall, Department, Section", "Organization structure & hierarchy"),
    ("production", "apps.production", "ProductionLine, WorkCell, MachineGroup, Machine, MachineSensor", "Production lines & machines"),
    ("personnel", "apps.personnel", "Employee, EmployeePosition, EmployeeSkill, EmployeeCertificate, EmployeeSupervisor", "HR & personnel management"),
    ("shift", "apps.shift", "ShiftType, ShiftCalendar, ShiftDate, ShiftAssignment, ShiftSwap, ShiftException", "Shift management & scheduling"),
    ("manufacturing", "apps.manufacturing", "Product, Recipe, BOM, Material, MaterialBatch, WorkOrder, ProductionRecord, ProductionDowntime, QualityCheck", "Core manufacturing execution"),
    ("kpi_engine", "apps.kpi_engine", "KPIDefinition, KPIInstance, KPIHistory, KPITarget, ScoreDefinition, ScoreTransaction, ScoreSummary", "KPI & scoring engine"),
    ("attendance", "apps.attendance", "AttendanceLog, AttendanceSummary", "Attendance tracking"),
    ("tasks", "apps.tasks", "TaskDefinition, TaskAssignment, TaskChecklist", "Task management"),
    ("rules", "apps.rules", "RuleDefinition, RuleExecutionLog", "Dynamic rule engine"),
])
p("")

h2("4.2 Service Layer Pattern")
p("")
p("Each app follows a Service Layer pattern to keep business logic out of views:")
p("")
code_block("""
models/          # Data layer
  __init__.py    # Re-exports all models
  employee.py    # Employee model
  skill.py       # EmployeeSkill model
  ...

services/        # Business logic layer
  __init__.py
  employee_service.py     # Employee CRUD + business rules
  shift_service.py        # Shift assignment + conflict detection
  attendance_service.py   # Clock-in/out + validation
  kpi_service.py          # KPI calculation + aggregation
  scoring_service.py      # Score computation + leaderboard
  rule_engine_service.py  # Rule matching + action execution
  production_service.py   # Work order dispatch + tracking

views.py         # Thin views -> delegate to services
serializers.py   # DRF serializers
urls.py          # Router
admin.py         # Django admin
""")
p("")

h2("4.3 Real-Time Architecture")
p("")
p("Real-time updates via Django Channels + WebSocket:")
p("")
code_block("""
consumers/
  machine_status.py     # Live machine status updates
  attendance_live.py    # Real-time clock-in/out events
  production_live.py    # Live production count
  kpi_live.py          # Real-time KPI updates
  alarm_live.py        # Integration with Phase 3 alarms
  notification_live.py # WebSocket notification push
""")
p("")

h2("4.4 Celery Tasks")
p("")
code_block("""
tasks/
  kpi_calculation.py     # Periodic KPI recalculation
  score_aggregation.py   # Daily score rollup
  shift_auto_assign.py   # Auto-assignment of shifts
  attendance_summary.py  # End-of-day attendance reporting
  rule_evaluation.py     # Async rule processing
  report_generation.py   # Scheduled report generation
""")
p("")

h1("5. Frontend Design")
p("")
h2("5.1 Route Structure")
p("")
code_block("""
/factory/[id]/
├── operations/                    # Operations Dashboard (Main MES Hub)
│   ├── page.tsx                   # Live OEE, production status, KPIs
│   ├── lines/                     # Production line overview
│   ├── machines/                  # Machine status board
│   ├── orders/                    # Active work orders
│   └── schedule/                  # Today's production schedule
├── organization/                  # Organization structure
│   ├── page.tsx                   # Org tree (Company→Machine)
│   ├── sites/                     # Factory sites
│   ├── departments/               # Department management
│   ├── lines/                     # Production line config
│   └── machines/                  # Machine registry
├── personnel/                     # Personnel management
│   ├── page.tsx                   # Employee directory
│   ├── [id]/                      # Employee profile
│   ├── new/                       # New employee
│   ├── skills/                    # Skills matrix
│   ├── certificates/              # Certifications
│   └── org-chart/                 # Org chart view
├── shifts/                        # Shift management
│   ├── page.tsx                   # Shift calendar
│   ├── types/                     # Shift type config
│   ├── assignments/               # Shift assignments
│   ├── swaps/                     # Shift swap requests
│   └── exceptions/                # Absence/vacation
├── production/                    # Production execution
│   ├── page.tsx                   # Production dashboard
│   ├── products/                  # Product catalog
│   ├── recipes/                   # Recipe management
│   ├── boms/                      # Bill of Materials
│   ├── materials/                 # Material management
│   ├── batches/                   # Batch tracking
│   ├── work-orders/               # Work orders
│   ├── work-orders/new/           # New work order
│   ├── work-orders/[id]/          # Work order detail
│   ├── records/                   # Production records
│   └── quality/                   # Quality checks
├── kpi/                           # KPI Engine
│   ├── page.tsx                   # KPI dashboard
│   ├── definitions/               # KPI definitions
│   ├── targets/                   # KPI targets
│   ├── scoring/                   # Scoring center
│   ├── leaderboard/               # Employee leaderboard
│   └── trends/                    # KPI trend analysis
├── attendance/                    # Attendance engine
│   ├── page.tsx                   # Live attendance board
│   ├── log/                       # Attendance log
│   ├── summary/                   # Daily summaries
│   └── reports/                   # Attendance reports
├── tasks/                         # Task management
│   ├── page.tsx                   # Task board
│   ├── templates/                 # Task templates
│   └── my-tasks/                  # My assigned tasks
├── rules/                         # Rule engine
│   ├── page.tsx                   # Rules list
│   ├── builder/                   # Rule builder (visual)
│   └── logs/                      # Rule execution logs
└── reports/                       # MES reports
    ├── page.tsx                   # Report center
    ├── production/                # Production reports
    ├── performance/               # Performance reports
    ├── attendance/                # Attendance reports
    └── kpi/                       # KPI reports
""")
p("")

h2("5.2 Frontend Components")
p("")
ul([
    "**TreeView** — Organization structure (Company→Machine) with expand/collapse, drag & drop",
    "**GanttChart** — Shift calendar, work order timeline",
    "**OEEGauge** — Real-time OEE gauge widget",
    "**MachineCard** — Machine status card (online/offline/error, production count)",
    "**Leaderboard** — Employee ranking with badges",
    "**ScoreCard** — Individual score summary with trend",
    "**AttendanceBoard** — Live clock-in/out grid",
    "**KPIChart** — Multi-variant KPI chart with targets",
    "**RuleBuilder** — Visual drag & drop rule builder (same pattern as Phase 3)",
    "**OrgChart** — Interactive organizational chart",
    "**SkillMatrix** — Skills heatmap per employee/team",
    "**ProductionTimeline** — Real-time production events timeline",
])
p("")

h1("6. UI/UX Design Language")
p("")
h2("6.1 Design Philosophy")
p("")
p("**\"Industrial Elegance\"** — Combining the precision of industrial software (SAP, Siemens, ABB) with the modern UX of consumer apps (Linear, Notion, Apple).")
p("")

h2("6.2 Design Tokens")
p("")
table(["Token", "Light Mode", "Dark Mode", "Usage"], [
    ("--bg-primary", "#ffffff", "#0a0a0f", "Page background"),
    ("--bg-secondary", "#f8f9fc", "#12121a", "Card background"),
    ("--bg-tertiary", "#f0f2f5", "#1a1a2e", "Surface / hover"),
    ("--text-primary", "#0f172a", "#f1f5f9", "Primary text"),
    ("--text-secondary", "#475569", "#94a3b8", "Secondary text"),
    ("--accent", "#2563eb", "#3b82f6", "Primary action"),
    ("--success", "#10b981", "#34d399", "Online / Good / Active"),
    ("--warning", "#f59e0b", "#fbbf24", "Warning / Moderate"),
    ("--danger", "#ef4444", "#f87171", "Alarm / Error / Offline"),
    ("--border", "#e2e8f0", "#1e293b", "Borders / dividers"),
    ("--glass", "rgba(255,255,255,0.7)", "rgba(255,255,255,0.05)", "Glassmorphism"),
])
p("")

h2("6.3 UI Patterns")
p("")
ul([
    "**Glassmorphism** — Cards, modals, sidebars with backdrop blur",
    "**Micro-interactions** — Smooth transitions, hover states, loading skeletons, success animations",
    "**Command Palette** — Cmd+K global search for everything",
    "**Quick Actions** — Floating action button for common tasks",
    "**Infinite Scroll** — For logs, records, timeline views",
    "**Drag & Drop** — Shift assignments, task prioritization, org tree",
    "**Real-Time Badges** — Live counters on sidebar navigation items",
    "**Split Panes** — Resizable panes for detailed views",
    "**Contextual Sidebar** — Right-side panel for detail context",
    "**Full RTL** — True right-to-left with Persian typography (IRANSans/Vazir)",
])

h1("7. Page Design & Wireframes")
p("")
h2("7.1 Operations Hub (Main MES Page)")
p("")
code_block("""
┌──────────────────────────────────────────────────────────────────┐
│ 🔍 Cmd+K Search  │  📅 Today: ۱۴۰۵/۰۵/۰۸  │  👤 Operator │  🌙 │
├──────────────────────────────────────────────────────────────────┤
│ ┌──────────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│ │   OEE ۸۷.۳%  │ │ Avail ۹۵%│ │ Perf ۹۲% │ │ Qual ۹۹% │       │
│ │   ▲ +۲.۱%    │ │   -۰.۵%  │ │   +۱.۸%  │ │   +۰.۳%  │       │
│ └──────────────┘ └──────────┘ └──────────┘ └──────────┘       │
├──────────────────────────────────────────────────────────────────┤
│ Lines: [خط ۱ 🟢 │ خط ۲ 🟡 │ خط ۳ 🔴 │ خط ۴ 🟢 │ خط ۵ ⚪]     │
├──────────────────────────────────────────────────────────────────┤
│ ┌─────────────────────┐ ┌─────────────────────────────────────┐ │
│ │ Machine Status      │ │ Active Work Orders                  │ │
│ │ ┌─────┐ ┌─────┐    │ │ ┌──────────────┬──────┬──────┬────┐│ │
│ │ │ M01 │ │ M02 │    │ │ │ Order        │Qty   │Done  │%   ││ │
│ │ │ 🟢  │ │ 🟢  │    │ │ │ WO-۲۴۰۱     │۱۰۰۰ │۸۵۰  │۸۵% ││ │
│ │ │ ۸۵۰ │ │ ۳۴۰ │    │ │ │ WO-۲۴۰۲     │۵۰۰  │۵۰۰  │۱۰۰%││ │
│ │ └─────┘ └─────┘    │ │ │ WO-۲۴۰۳     │۲۰۰۰ │۱۲۰۰ │۶۰% ││ │
│ │ ┌─────┐ ┌─────┐    │ │ └──────────────┴──────┴──────┴────┘│ │
│ │ │ M03 │ │ M04 │    │ └─────────────────────────────────────┘ │
│ │ │ 🔴  │ │ 🟡  │    │                                         │
│ │ │  ۰  │ │ ۲۰۰ │    │ ┌─────────────────────────────────────┐ │
│ │ └─────┘ └─────┘    │ │ Production Timeline                  │ │
│ └─────────────────────┘ │ ████████████████████░░░░░ ۸۵%      │ │
│                         └─────────────────────────────────────┘ │
├──────────────────────────────────────────────────────────────────┤
│ 📊 KPI Trend: [OEE ████████████████░░  ██████████████████░]    │
└──────────────────────────────────────────────────────────────────┘
""")
p("")

h2("7.2 Employee Profile Page")
p("")
code_block("""
┌──────────────────────────────────────────────────────────────────┐
│ ← Personnel  │  👤 علی محمدی  │  کد: EMP-۰۰۴۲  │  🟢 فعال     │
├──────────────────────────────────────────────────────────────────┤
│ ┌──────┐ ┌────────────────────────────────────────────────────┐ │
│ │Photo │ │ 📋 اطلاعات پایه                                     │ │
│ │🖼️   │ │ کد ملی: ۰۰۴۲۱۵۶۷۸۹۰                                │ │
│ │      │ │ سمت: اپراتور خط ۲                                  │ │
│ │      │ │ دپارتمان: تولید                                    │ │
│ │Sign  │ │ خط: خط تولید ۲                                    │ │
│ │🖊️   │ │ شیفت: صبح (۶-۱۴)                                  │ │
│ └──────┘ │ سرپرست: رضا کریمی                                 │ │
│          │ مدیر: مهندس حسینی                                  │ │
│          │ تاریخ استخدام: ۱۴۰۲/۰۳/۰۱                         │ │
│          └────────────────────────────────────────────────────┘ │
├──────────────────────────────────────────────────────────────────┤
│ 📊 Performance                                     📅 این ماه   │
│ ┌──────────┬──────────┬──────────┬──────────┬──────────┐       │
│ │ Score    │ حضور     │ بهره‌وری │ کیفیت    │ اخطار    │       │
│ │ ۸۹۵ pts │ ۹۸%     │ ۹۲%     │ ۹۷%     │ ۰       │       │
│ │ 🥇 rank ۳ │          │          │          │          │       │
│ └──────────┴──────────┴──────────┴──────────┴──────────┘       │
├──────────────────────────────────────────────────────────────────┤
│ 📋 مهارت‌ها و گواهینامه‌ها                                      │
│ ┌──────────┬──────────┬────────┬────────┬──────────┐           │
│ │ مهارت    │ سطح      │ تاریخ  │ انقضا  │ وضعیت    │           │
│ │ اپراتوری │ Advanced │ ۱۴۰۳/۰۶│ ۱۴۰۵/۰۶│ 🟢 معتبر │           │
│ │ HSE      │ Certified│ ۱۴۰۴/۰۱│ ۱۴۰۶/۰۱│ 🟢 معتبر │           │
│ └──────────┴──────────┴────────┴────────┴──────────┘           │
├──────────────────────────────────────────────────────────────────┤
│ 📅 شیفت‌های این ماه                │ 🏆 امتیازات                 │
│ ┌──────┬──────┬──────┬──────┐      │ ┌──────┬──────────┐       │
│ │ شنبه │ یکشن│ دوشن│ سهشن│      │ │ تاریخ│ امتیاز   │       │
│ │ صبح  │ صبح  │ عصر  │ عصر  │      │ │ ۰۵/۰۵│ +۱۰ (رکورد)│       │
│ │ ۶-۱۴ │ ۶-۱۴ │ ۱۴-۲۲│ ۱۴-۲۲│      │ │ ۰۵/۰۴│ -۵ (تأخیر)│       │
│ └──────┴──────┴──────┴──────┘      │ │ ۰۵/۰۳│ +۱۵ (عالی)│       │
│                                     │ └──────┴──────────┘       │
└──────────────────────────────────────────────────────────────────┘
""")
p("")

h2("7.3 Shift Calendar Page")
p("")
code_block("""
┌──────────────────────────────────────────────────────────────────┐
│ ← Operations  │  📅 تقویم شیفت  │  ۱۴۰۵/۰۵  │  [مرداد]        │
├──────────────────────────────────────────────────────────────────┤
│ [ماه قبل]  [این ماه]  [ماه بعد]  ▼ خط تولید: [همه]              │
├──────────────────────────────────────────────────────────────────┤
│ ┌──────────┬──────────┬──────────┬──────────┬──────────┐       │
│ │ شنبه    │ یکشنبه  │ دوشنبه  │ سه‌شنبه│ چهارشنبه│       │
│ │ ۰۵/۰۵   │ ۰۶/۰۵   │ ۰۷/۰۵   │ ۰۸/۰۵   │ ۰۹/۰۵   │       │
│ ├──────────┼──────────┼──────────┼──────────┼──────────┤       │
│ │ صبح      │ صبح      │ عصر      │ عصر      │ شب       │       │
│ │ علی ☑    │ علی ☑    │ رضا ☑    │ رضا ☑    │ امیر ☑   │       │
│ │ ۶-۱۴     │ ۶-۱۴     │ ۱۴-۲۲   │ ۱۴-۲۲   │ ۲۲-۰۶   │       │
│ │ خط ۱ 🟢  │ خط ۱ 🟢  │ خط ۲ 🟢  │ خط ۲ 🟢  │ خط ۳ 🟡  │       │
│ ├──────────┼──────────┼──────────┼──────────┼──────────┤       │
│ │ عصر      │ عصر      │ شب       │ شب       │ صبح      │       │
│ │ ...      │ ...      │ ...      │ ...      │ ...      │       │
│ └──────────┴──────────┴──────────┴──────────┴──────────┘       │
├──────────────────────────────────────────────────────────────────┤
│ Employee Summary:  👤 فعال: ۲۴  │  📋 تعویض شیفت: ۳ درخواست  │
└──────────────────────────────────────────────────────────────────┘
""")
p("")

h1("8. Organization Structure Design")
p("")
h2("8.1 Hierarchy Model")
p("")
p("The organization structure uses a **Nested Set / Materialized Path** pattern for efficient tree queries. Each level is a separate model with a `parent` FK to the parent level.")
p("")
code_block("""
Company (Root Tenant)
  └── FactorySite
        └── Building
              └── Floor
                    └── ProductionHall
                          ├── Department
                          │     ├── Section
                          │     └── ...
                          └── ProductionLine
                                ├── WorkCell
                                ├── MachineGroup
                                │     └── Machine
                                │           ├── MachineSensor
                                │           └── MachineDocument
                                └── ...
""")
p("")

h2("8.2 Key Design Decisions")
p("")
ul([
    "**Unlimited depth** — Organization can be as shallow or deep as needed",
    "**Polymorphic paths** — Any entity can reference any level (e.g., KPI can be per ProductionLine or per Machine)",
    "**Inheritance** — Child nodes inherit properties (shift, supervisors, materials) from parent unless overridden",
    "**Time-effective** — Structure changes are time-bounded (e.g., Machine moves from Line A to Line B from next week)",
    "**Permission propagation** — Permissions assigned at higher levels cascade down",
])

h1("9. Shift Management Design")
p("")
h2("9.1 Shift Types")
p("")
table(["Type", "Code", "Start", "End", "Break", "Rotational"], [
    ("Morning", "morning", "06:00", "14:00", "10:00-10:15", "No"),
    ("Afternoon", "afternoon", "14:00", "22:00", "18:00-18:15", "No"),
    ("Night", "night", "22:00", "06:00", "02:00-02:15", "No"),
    ("Rotational A", "rot_a", "06:00", "18:00", "12:00-12:30", "Yes (Week A)"),
    ("Rotational B", "rot_b", "18:00", "06:00", "00:00-00:30", "Yes (Week B)"),
    ("Floating", "float", "Flex", "Flex", "Flex", "No"),
    ("Overtime", "overtime", "14:00", "18:00", "None", "No"),
    ("Holiday", "holiday", "08:00", "12:00", "None", "No"),
])
p("")

h2("9.2 Shift Auto-Assignment Algorithm")
p("")
ol([
    "Fetch all active employees for ProductionLine X",
    "Determine shift pattern (fixed/rotational/floating)",
    "Check competency requirements for machines in line",
    "Check certification validity for dangerous equipment",
    "Balance workload — no employee gets 3 consecutive night shifts",
    "Resolve conflicts — no employee assigned to 2 lines simultaneously",
    "Generate proposal → Supervisor reviews → Auto-approve after 24h",
    "Push notification to assigned employees",
])

h1("10. Production Line Design")
p("")
h2("10.1 Production Line Configuration")
p("")
p("Each ProductionLine has the following configurable parameters:")
p("")
ul([
    "**Basic:** name, code, description, type (assembly/process/packaging/mixed)",
    "**Capacity:** theoretical capacity (units/hr), target OEE %, max load %",
    "**Schedule:** operating hours, shift pattern, holidays",
    "**Materials:** default materials, BOM, recipe",
    "**Products:** list of products that can run on this line",
    "**Personnel:** minimum operators, required skills, supervisor",
    "**Machines:** sequence of machines/workstations",
    "**Quality:** inspection points, sampling rate, defect codes",
    "**KPI Targets:** target OEE, availability, performance, quality",
])

h1("11. Machine Management Design")
p("")
h2("11.1 Machine Status Model")
p("")
code_block("""
Machine Status:
  ├── 🟢 Running (Online, Producing)
  ├── 🟡 Idle (Online, Not Producing)
  ├── 🔴 Down (Offline / Error)
  ├── ⚪ Scheduled Maintenance
  ├── 🟣 Setup / Changeover
  └── ⚫ Disabled / Retired
""")
p("")

h2("11.2 Machine Telemetry (TimescaleDB Hypertable)")
p("")
code_block("""
CREATE TABLE machine_telemetry (
  time        TIMESTAMPTZ NOT NULL,
  machine_id  UUID NOT NULL,
  sensor_id   UUID,
  value       DOUBLE PRECISION,
  quality     VARCHAR(20),
  FOREIGN KEY (machine_id) REFERENCES machine(id)
);
SELECT create_hypertable('machine_telemetry', 'time');

-- Continuous aggregates for performance
CREATE MATERIALIZED VIEW machine_hourly_summary
WITH (timescaledb.continuous) AS
SELECT time_bucket('1 hour', time) AS bucket,
       machine_id,
       AVG(value) as avg_value,
       MAX(value) as max_value,
       MIN(value) as min_value
FROM machine_telemetry
GROUP BY bucket, machine_id;
""")
p("")

h1("12. Personnel Management Design")
p("")
h2("12.1 Employee Lifecycle")
p("")
code_block("""
Hire → Onboarding → Active → Performance → Promotion/Transfer → Exit

States:
  draft        → Initial record, pending approval
  active       → Currently employed
  suspended    → Temporarily suspended
  terminated   → Employment ended
  archived     → Historical record
""")
p("")

h2("12.2 Position Types")
p("")
table(["Position", "Level", "Reports To", "Scope"], [
    ("Factory Manager", "Executive", "CEO/COO", "Entire factory"),
    ("Production Manager", "Senior", "Factory Manager", "All production lines"),
    ("Quality Manager", "Senior", "Factory Manager", "Quality department"),
    ("Maintenance Manager", "Senior", "Factory Manager", "Maintenance team"),
    ("Warehouse Manager", "Senior", "Factory Manager", "Warehouse"),
    ("Supervisor", "Mid", "Production Manager", "1-3 lines"),
    ("Shift Supervisor", "Mid", "Supervisor", "Single shift"),
    ("Operator", "Staff", "Shift Supervisor", "Machine/line"),
    ("Technician", "Staff", "Maintenance Manager", "Machines"),
    ("Inspector", "Staff", "Quality Manager", "Quality checks"),
    ("Warehouse Keeper", "Staff", "Warehouse Manager", "Inventory"),
    ("Forklift Driver", "Staff", "Warehouse Manager", "Material handling"),
    ("Admin Staff", "Staff", "Admin Manager", "Office"),
    ("Contractor", "External", "Project Manager", "Specific project"),
    ("Visitor", "External", "Security", "Temporary access"),
    ("Custom", "Any", "Any", "User-defined"),
])

h1("13. KPI Engine Design")
p("")
h2("13.1 Architecture")
p("")
code_block("""
┌──────────────────────────────────────────────────────────────┐
│                      KPI ENGINE                              │
│                                                              │
│  KPIDefinition ← Formula (Expression Engine)                 │
│       │                                                      │
│       ▼                                                      │
│  KPIInstance (Polymorphic: entity_type + entity_id)          │
│   │    │    │    │    │                                      │
│   ▼    ▼    ▼    ▼    ▼                                      │
│  Per Operator  Per Line  Per Machine  Per Shift  Per Factory │
│       │                                                      │
│       ▼                                                      │
│  KPIHistory (TimescaleDB hypertable)                         │
│       │                                                      │
│       ▼                                                      │
│  Visualization (Trend chart, Gauge, Comparison)              │
└──────────────────────────────────────────────────────────────┘
""")
p("")

h2("13.2 KPI Definitions (25+ Pre-Built)")
p("")
table(["KPI", "Category", "Formula", "Unit", "Refresh"], [
    ("OEE", "Overall", "Availability × Performance × Quality", "%", "Real-time"),
    ("Availability", "Machine", "Run Time / Planned Time", "%", "Real-time"),
    ("Performance", "Machine", "Actual Speed / Ideal Speed", "%", "Real-time"),
    ("Quality", "Quality", "Good Units / Total Units", "%", "Per batch"),
    ("Downtime", "Machine", "Sum of all downtime events", "Minutes", "Real-time"),
    ("Uptime", "Machine", "Planned Time - Downtime", "Minutes", "Real-time"),
    ("Production Count", "Production", "Sum of good units", "Units", "Real-time"),
    ("Reject Count", "Quality", "Sum of rejected units", "Units", "Real-time"),
    ("Scrap Rate", "Quality", "Scrap Units / Total Units", "%", "Per batch"),
    ("Yield", "Quality", "Good Output / Input Material", "%", "Per batch"),
    ("Cycle Time", "Production", "Total Time / Units Produced", "Seconds", "Real-time"),
    ("Lead Time", "Production", "WO Completion - WO Start", "Hours", "Per WO"),
    ("Takt Time", "Production", "Available Time / Customer Demand", "Seconds", "Daily"),
    ("MTBF", "Maintenance", "Total Uptime / # Failures", "Hours", "Weekly"),
    ("MTTR", "Maintenance", "Total Downtime / # Failures", "Minutes", "Weekly"),
    ("Energy Consumption", "Utility", "Total kWh consumed", "kWh", "Hourly"),
    ("Material Consumption", "Materials", "Material Used / Good Units", "kg/unit", "Per batch"),
    ("Labor Efficiency", "HR", "Standard Hours / Actual Hours", "%", "Daily"),
    ("Attendance Rate", "HR", "Days Present / Total Days", "%", "Monthly"),
    ("Late Arrival Rate", "HR", "Late Days / Total Days", "%", "Monthly"),
    ("Overtime Rate", "HR", "Overtime Hours / Regular Hours", "%", "Weekly"),
    ("Idle Time", "Machine", "Machine Idle / Total Time", "%", "Real-time"),
    ("Alarm Response Time", "Safety", "Ack Time - Alarm Time", "Seconds", "Per event"),
    ("Safety Score", "Safety", "Based on incidents & audits", "Score", "Monthly"),
    ("Custom KPI", "Custom", "User-defined formula", "Any", "Configurable"),
])
p("")

h2("13.3 Formula Expression Engine")
p("")
p("KPI formulas support:")
p("")
ul([
    "**Arithmetic:** +, -, *, /, %, ^",
    "**Aggregations:** SUM(), AVG(), MIN(), MAX(), COUNT(), MEDIAN()",
    "**Time functions:** HOUR(), DAY(), WEEK(), MONTH(), NOW(), DATERANGE()",
    "**Conditional:** IF(condition, then, else), SWITCH(), CASE()",
    "**Lookup:** GET_KPI(entity_type, entity_id, kpi_code, period)",
    "**Machine-specific:** DOWNTIME(machine_id), PRODUCTION(line_id), SPEED(machine_id)",
    "**Example:** `(AVAILABILITY(line_1) * PERFORMANCE(line_1) * QUALITY(line_1)) / 10000`",
])

h1("14. Performance Engine Design")
p("")
h2("14.1 Performance Evaluation Levels")
p("")
table(["Level", "Entity Type", "Evaluated By", "Period"], [
    ("Operator", "employee", "Shift Supervisor", "Daily / Weekly"),
    ("Shift Supervisor", "employee", "Supervisor", "Weekly / Monthly"),
    ("Supervisor", "employee", "Production Manager", "Monthly"),
    ("Production Line", "production_line", "Production Manager", "Daily / Weekly"),
    ("Machine", "machine", "Maintenance Manager", "Weekly / Monthly"),
    ("Shift", "shift_date", "Supervisor", "Daily"),
    ("Product", "product", "Quality Manager", "Per batch"),
    ("Factory", "factory_site", "Factory Manager", "Monthly"),
    ("Work Order", "work_order", "Production Manager", "Per WO"),
])
p("")

h2("14.2 Performance Score Calculation")
p("")
p("Each entity's performance is calculated as a weighted composite of relevant KPIs:")
p("")
code_block("""
Performance_Score = Σ(KPI_Weight × KPI_Normalized_Value) / Σ(KPI_Weight)

Where:
  KPI_Normalized_Value = (actual_value - min_threshold) / (target_value - min_threshold)
  Clamped to [0, 100] range
  Result: 0-100 score

Example — Operator Performance:
  Attendance (Weight: 20)  × 98%     = 19.6
  Quality (Weight: 25)      × 97%     = 24.25
  Productivity (Weight: 30) × 92%     = 27.6
  Safety (Weight: 15)       × 100%    = 15.0
  Discipline (Weight: 10)   × 95%     = 9.5
  ──────────────────────────────────────────
  Total: 95.95 / 100 → Grade: A
""")
p("")

h1("15. Attendance Engine Design")
p("")
h2("15.1 Clock-In/Out Methods")
p("")
table(["Method", "Data Captured", "Security Level", "Use Case"], [
    ("QR Code", "Employee ID, timestamp, location", "Medium", "Standard entry"),
    ("RFID Badge", "Badge ID, timestamp", "Medium", "Fast entry"),
    ("GPS", "Lat/Lng, timestamp, address", "Low", "Mobile workers"),
    ("Face Recognition", "Face vector, timestamp, photo", "High", "Secure areas"),
    ("Manual (Supervisor)", "Employee ID, timestamp, notes", "Medium", "Exception handling"),
    ("Self-Service (Kiosk)", "Employee ID, PIN, photo", "Medium", "Factory floor"),
])
p("")

h2("15.2 Attendance Rules")
p("")
code_block("""
Rules (configurable):
  - Late threshold: > 5 min = late, > 30 min = half-day absence
  - Early leave: > 5 min before shift end = early leave
  - Overtime: > 15 min after shift end = eligible for overtime
  - Missing clock-in or clock-out = auto-flagged for supervisor review
  - GPS radius: must be within 500m of factory site
  - Consecutive late: 3x = 1 point penalty, 5x = written warning
""")

h1("16. Rule Engine Design")
p("")
h2("16.1 Rule Structure")
p("")
p("Rules use the same JSON AST pattern as Phase 3 Alarm Rules:")
p("")
code_block("""
{
  "id": "uuid",
  "name": "Shift Supervisor Checklist Late",
  "trigger_event": "checklist.incomplete",
  "conditions": {
    "operator": "AND",
    "conditions": [
      { "field": "entity_type", "operator": "==", "value": "shift_supervisor" },
      { "field": "checklist_name", "operator": "==", "value": "shift_handover" },
      { "field": "elapsed_minutes", "operator": ">", "value": 10 }
    ]
  },
  "actions": [
    { "type": "score", "target": "employee", "points": -5, "reason": "Checklist late" },
    { "type": "penalty", "target": "employee", "deduct_minutes": 30 },
    { "type": "violation", "severity": "minor" },
    { "type": "notify", "channel": "in_app", "role": "production_manager",
      "message": "سرشیفت {name} چک لیست را تأخیر کرد" },
    { "type": "log", "category": "personnel_record" },
    { "type": "counter", "name": "checklist_late_count", "threshold": 3,
      "actions": [{ "type": "notify", "severity": "warning" }] },
    { "type": "counter", "name": "checklist_late_count", "threshold": 5,
      "actions": [{ "type": "status_change", "target": "employee", "status": "suspended" }] }
  ],
  "is_active": true,
  "priority": 5
}
""")
p("")

h2("16.2 Trigger Events")
p("")
p("The rule engine can trigger on any system event:")
p("")
ul([
    "**Attendance events:** clock_in, clock_out, late, absent, early_leave, overtime",
    "**Production events:** production_start, production_end, batch_complete, quality_fail",
    "**Machine events:** machine_start, machine_stop, machine_error, maintenance_due",
    "**Scoring events:** score_gained, score_lost, rank_changed, threshold_reached",
    "**Shift events:** shift_start, shift_end, swap_requested, exception_created",
    "**Task events:** task_assigned, task_completed, task_overdue, checklist_incomplete",
    "**KPI events:** kpi_above_target, kpi_below_target, kpi_trend_changed",
    "**Time events:** cron_schedule, time_of_day, day_of_week, date_reached",
])

h1("17. Scoring Engine Design")
p("")
h2("17.1 Points System")
p("")
table(["Category", "Action", "Points", "Period Limit"], [
    ("Attendance", "On-time arrival (no late for 2 weeks)", "+10", "Bi-weekly"),
    ("Attendance", "Perfect attendance (month)", "+50", "Monthly"),
    ("Performance", "Exceed daily target by >20%", "+15", "Daily"),
    ("Performance", "Zero defects shift", "+20", "Per shift"),
    ("Performance", "OEE above 95% for shift", "+25", "Per shift"),
    ("Quality", "Caught defect before QC", "+30", "Per event"),
    ("Safety", "Reported safety hazard", "+20", "Per report"),
    ("Safety", "No safety incidents (team, monthly)", "+40", "Monthly"),
    ("Innovation", "Submitted improvement suggestion", "+10", "Per suggestion"),
    ("Innovation", "Implemented improvement", "+50", "Per implementation"),
    ("Negative", "Late arrival", "-5", "Per event"),
    ("Negative", "Absent without notice", "-20", "Per event"),
    ("Negative", "Quality defect caused by operator", "-15", "Per event"),
    ("Negative", "Safety violation", "-50", "Per event"),
    ("Negative", "Checklist incomplete", "-5", "Per event"),
    ("Negative", "Machine damage (negligence)", "-100", "Per event"),
])
p("")

h2("17.2 Leaderboard & Ranking")
p("")
code_block("""
Rankings (refreshed daily):
  🥇 Top 10 Operators (this month)
  🥇 Best Shift Team (this week)
  🥇 Best Production Line (this month)
  🥇 Most Improved (this quarter)
  🏆 Employee of the Month (highest score)
  🏆 Safest Line (zero incidents)
  📊 Department Ranking (average score)
  📉 Needs Improvement (bottom 5)
""")

h1("18. Dashboards")
p("")
h2("18.1 Dashboard Types")
p("")
table(["Dashboard", "Audience", "Key Widgets"], [
    ("Operations Hub", "Factory Manager, Supervisors", "OEE gauge, line status, active WOs, KPI trends, alerts"),
    ("Shift Dashboard", "Shift Supervisor", "Attendance board, machine status, production counters, quality alerts"),
    ("Machine Dashboard", "Maintenance Manager, Technician", "Machine grid, status, MTBF/MTTR, maintenance schedule, alarms"),
    ("Personnel Dashboard", "HR Manager, Factory Manager", "Attendance %, score distribution, top performers, vacancies"),
    ("KPI Command Center", "Production Manager, Plant Manager", "All KPIs, trends, targets, comparisons, drill-down"),
    ("Quality Dashboard", "Quality Manager", "Defect rate, yield, top defects, inspection results, trends"),
    ("Scoring Center", "All Employees, Managers", "Leaderboard, my score, recent transactions, rankings"),
    ("Production Analytics", "Factory Manager, Business Analyst", "Production vs target, line comparison, shift comparison, trends"),
    ("Energy Dashboard", "Utility Manager, Factory Manager", "Energy consumption, cost, peak demand, trends"),
    ("Executive Summary", "CEO, COO, VP Operations", "Cross-factory OEE, production, quality, safety, cost"),
])
p("")

h1("19. Reports")
p("")
h2("19.1 Report Types")
p("")
table(["Report", "Type", "Output Formats"], [
    ("Daily Production Report", "PDF / Excel", "Production by line, OEE, downtime, quality"),
    ("Shift Handover Report", "PDF", "Shift summary, incidents, WIP, notes"),
    ("Machine Utilization Report", "PDF / Excel", "Machine uptime, downtime, MTBF, MTTR"),
    ("Quality Report", "PDF / Excel", "Defect analysis, yield, scrap, Pareto"),
    ("Employee Performance Report", "PDF", "Score, attendance, productivity, rank"),
    ("Attendance Summary", "PDF / Excel", "Present, absent, late, overtime by department"),
    ("KPI Monthly Review", "PDF / Excel / PPT", "All KPIs vs target, trends, action items"),
    ("OEE Analysis Report", "PDF / Excel", "OEE breakdown, loss analysis, improvement"),
    ("Material Consumption Report", "Excel", "Material usage, waste, batch details"),
    ("Work Order Summary", "PDF / Excel", "WO status, completion %, cycle time"),
    ("Scoring & Leaderboard", "PDF", "Monthly scores, rankings, top performers"),
    ("Energy Consumption Report", "PDF / Excel", "Energy by line, cost, trends"),
    ("Custom Report Builder", "Interactive", "User-defined columns, filters, grouping"),
])
p("")

h1("20. API Design")
p("")
h2("20.1 API Endpoints")
p("")
code_block("""
# Organization Structure
GET/POST    /api/factory-structure/          # Tree hierarchy
GET/PUT/DEL /api/factory-structure/:id/      # Node CRUD
POST        /api/factory-structure/:id/move/ # Move node in tree

# Personnel
GET/POST    /api/personnel/employees/                 # Employee list CRUD
GET/PUT/DEL /api/personnel/employees/:id/             # Employee detail
POST        /api/personnel/employees/:id/photo/       # Upload photo
POST        /api/personnel/employees/:id/signature/   # Upload signature
GET/POST    /api/personnel/skills/                    # Skills matrix
GET/POST    /api/personnel/certificates/             # Certifications
GET         /api/personnel/org-chart/                # Org chart

# Shift Management
GET/POST    /api/shifts/types/                      # Shift type CRUD
GET/POST    /api/shifts/calendars/                  # Calendar CRUD
GET/POST    /api/shifts/assignments/                # Assignment CRUD
POST        /api/shifts/assignments/auto/           # Auto-assign
GET/POST    /api/shifts/swaps/                      # Swap requests
POST        /api/shifts/swaps/:id/approve/          # Approve swap
GET/POST    /api/shifts/exceptions/                 # Absence/leave

# Production Lines
GET/POST    /api/production/lines/                  # Line CRUD
GET/PUT/DEL /api/production/lines/:id/              # Line detail
GET/POST    /api/production/machines/               # Machine CRUD
GET/PUT/DEL /api/production/machines/:id/           # Machine detail
POST        /api/production/machines/:id/status/    # Update status
GET         /api/production/machines/:id/telemetry/ # Machine telemetry
GET/POST    /api/production/products/               # Product CRUD
GET/POST    /api/production/recipes/                # Recipe CRUD
GET/POST    /api/production/boms/                   # BOM CRUD
GET/POST    /api/production/materials/              # Material CRUD

# Work Orders
GET/POST    /api/production/work-orders/                 # WO CRUD
GET/PUT/DEL /api/production/work-orders/:id/             # WO detail
POST        /api/production/work-orders/:id/start/       # Start WO
POST        /api/production/work-orders/:id/complete/    # Complete WO
POST        /api/production/work-orders/:id/hold/        # Hold WO
GET         /api/production/records/                     # Production records
GET/POST    /api/production/quality/                     # Quality checks
GET/POST    /api/production/downtime/                    # Downtime events

# KPI Engine
GET/POST    /api/kpi/definitions/                  # KPI definition CRUD
GET/PUT/DEL /api/kpi/definitions/:id/              # KPI definition detail
GET         /api/kpi/instances/                    # KPI instance values
GET         /api/kpi/instances/:id/history/        # KPI history (time-series)
GET/POST    /api/kpi/targets/                      # KPI targets
GET         /api/kpi/dashboard/                    # KPI dashboard aggregate
GET         /api/kpi/compare/                      # Cross-entity KPI comparison

# Scoring Engine
GET/POST    /api/scoring/definitions/              # Scoring rule definitions
GET         /api/scoring/transactions/             # Score transaction log
GET         /api/scoring/summary/                  # Score summary by period
GET         /api/scoring/leaderboard/              # Leaderboard
GET         /api/scoring/my-score/                 # Current user's score

# Attendance
POST        /api/attendance/clock-in/              # Clock in
POST        /api/attendance/clock-out/             # Clock out
GET         /api/attendance/log/                   # Attendance log
GET         /api/attendance/summary/               # Daily summary
GET         /api/attendance/board/                 # Live attendance board

# Tasks
GET/POST    /api/tasks/definitions/                # Task template CRUD
GET/POST    /api/tasks/assignments/                # Task assignment CRUD
POST        /api/tasks/assignments/:id/complete/   # Complete task
POST        /api/tasks/assignments/:id/checklist/  # Update checklist

# Rules Engine
GET/POST    /api/rules/definitions/                # Rule CRUD
GET/PUT/DEL /api/rules/definitions/:id/            # Rule detail
POST        /api/rules/definitions/:id/test/       # Test rule
GET         /api/rules/logs/                       # Rule execution log

# Dashboards
GET         /api/dashboards/mes/operations/        # Operations hub data
GET         /api/dashboards/mes/shift/             # Shift dashboard data
GET         /api/dashboards/mes/machine/           # Machine dashboard data
GET         /api/dashboards/mes/personnel/         # Personnel dashboard
GET         /api/dashboards/mes/kpi/               # KPI command center
GET         /api/dashboards/mes/quality/           # Quality dashboard
GET         /api/dashboards/mes/energy/            # Energy dashboard
GET         /api/dashboards/mes/executive/         # Executive summary

# Reports
POST        /api/reports/mes/production/           # Generate production report
POST        /api/reports/mes/quality/              # Generate quality report
POST        /api/reports/mes/performance/          # Generate performance report
POST        /api/reports/mes/attendance/           # Generate attendance report
POST        /api/reports/mes/kpi/                  # Generate KPI report
""")

h1("21. Development Standards")
p("")
h2("21.1 Coding Standards")
p("")
ul([
    "**Python:** PEP 8, type hints, Google-style docstrings, isort + black formatting",
    "**TypeScript:** Prettier, ESLint (Airbnb config), strict mode",
    "**Django:** Class-based views, service layer pattern, select_related/prefetch_related for perf",
    "**React/Next.js:** Server components by default, 'use client' only when needed, React Query for server state",
    "**Database:** All models with created_at/updated_at, soft-delete with deleted_at, UUID PKs",
    "**API:** DRF ViewSets, Spectacular for OpenAPI docs, filtering via django-filter",
    "**Testing:** pytest for backend, Vitest + React Testing Library for frontend, minimum 80% coverage",
    "**Version Control:** Conventional Commits (feat/fix/refactor/docs/test), feature branches, PR review required",
])
p("")

h2("21.2 Performance Standards")
p("")
ul([
    "**API Response Time:** < 200ms for 95th percentile (p95)",
    "**Dashboard Load:** < 1s for any dashboard with default date range",
    "**Real-Time Updates:** WebSocket push with < 500ms latency",
    "**KPI Calculation:** Scheduled via Celery Beat, refresh intervals: real-time (5s), high (30s), medium (5min), low (1h)",
    "**Database Queries:** N+1 avoided, max 10 queries per API call (excluding dashboard aggregates)",
    "**Frontend Bundle:** Initial JS < 150KB, code-split by route, lazy-load heavy components",
    "**Image Optimization:** Next.js Image with WebP, lazy loading, responsive sizes",
])

h1("22. Development Roadmap")
p("")
h2("22.1 Phase Breakdown")
p("")
table(["Phase", "Duration", "Scope", "Apps"], [
    ("4.1 Foundation", "2 weeks", "Org structure, Personnel, Shift management", "factory, personnel, shift"),
    ("4.2 Production Core", "3 weeks", "Production lines, Machines, Products, BOM, Materials", "production, manufacturing"),
    ("4.3 Work Orders & Tracking", "2 weeks", "Work orders, production records, quality, downtime", "manufacturing"),
    ("4.4 KPI Engine", "2 weeks", "KPI definitions, calculation, history, targets", "kpi_engine"),
    ("4.5 Scoring & Performance", "2 weeks", "Score definitions, transactions, leaderboard, rules", "kpi_engine, rules"),
    ("4.6 Attendance & Tasks", "1.5 weeks", "Clock-in/out, QR/RFID, attendance summary, tasks", "attendance, tasks"),
    ("4.7 Rule Engine", "2 weeks", "Rule definitions, condition builder, execution, counter", "rules"),
    ("4.8 Dashboards & Reports", "3 weeks", "All dashboards, report generation, export", "dashboards, reports"),
    ("4.9 Integration Testing", "1.5 weeks", "Phase 3-4 integration, API tests, UI tests", "All"),
    ("4.10 Polish & Deploy", "1 week", "Performance tuning, i18n, RTL, dark mode, docs", "All"),
])
p("")
b("Total Estimated Duration: 20 weeks (5 months)")
p("")

h2("22.2 Priority Matrix")
p("")
table(["Priority", "Items", "Rationale"], [
    ("P0 — Must Have", "Org structure, Personnel, Shift, Production Lines, Work Orders", "Core MES functionality"),
    ("P1 — Critical", "KPI Engine, Scoring, Attendance, Basic Dashboards", "Operational value"),
    ("P2 — High", "Rule Engine, Quality, Machine Telemetry, Reports", "Advanced features"),
    ("P3 — Medium", "Advanced Analytics, Leaderboard, Competency, Custom Reports", "Optimization"),
    ("P4 — Nice to Have", "Energy Dashboard, Executive Summary, Face Recognition", "Differentiation"),
])
p("")

h1("Appendix A: Integration with Phase 3")
p("")
p("The MES Core (Phase 4) integrates deeply with the Phase 3 Alarm/Notification engine:")
p("")
ul([
    "**Shift-Aware Alarms:** Phase 3 alarm rules use `ShiftAssignment` to determine who is on duty",
    "**Personnel-Aware Notifications:** Notifications route through `Employee.position` and `Employee.supervisor`",
    "**Machine Alarms:** Phase 3 `AlarmRule.source='machine'` links to Phase 4 `Machine` model",
    "**Lock Screen:** When a critical alarm fires, the system locks the shift supervisor's screen",
    "**Performance Impact:** Unresolved alarms negatively affect the operator/line KPI score",
    "**Rule Engine Bridge:** Phase 3 alarm events can trigger Phase 4 scoring rules",
    "**Unified Notifications:** Notification dispatch from Phase 3 sends to on-shift personnel via Phase 4 shift data",
])

h1("Appendix B: Multi-Tenant Considerations")
p("")
ul([
    "**Data Isolation:** All tables include `tenant_id` (FactorySite FK). Every query filters by tenant.",
    "**Tenant Config:** Each tenant has independent org structure, shifts, products, materials, rules, KPI targets",
    "**Cross-Tenant Visibility:** Optional (e.g., HQ can view all factories read-only)",
    "**Resource Limits:** Per-tenant: max employees, max machines, max API calls/sec, max storage",
    "**White-Labeling:** Each tenant can have custom logo, colors, domain, timezone, language",
    "**Onboarding:** Self-service tenant creation with initial setup wizard (org structure, default shifts, admin users)"])

h1("Appendix C: Glossary")
p("")
table(["Term", "Definition"], [
    ("MES", "Manufacturing Execution System — controls and monitors production on the shop floor"),
    ("OEE", "Overall Equipment Effectiveness — Availability × Performance × Quality"),
    ("MTBF", "Mean Time Between Failures — reliability metric"),
    ("MTTR", "Mean Time To Repair — maintainability metric"),
    ("BOM", "Bill of Materials — list of materials needed to produce a product"),
    ("Recipe", "Manufacturing instructions/routing for a product"),
    ("Work Order", "Authorization to produce a specific quantity of a product"),
    ("Takt Time", "Production rate needed to meet customer demand"),
    ("WIP", "Work In Progress — partially finished goods"),
    ("Scrap", "Material that cannot be reworked and is discarded"),
    ("Yield", "Percentage of good product from total input"),
    ("SOP", "Standard Operating Procedure"),
    ("ERP", "Enterprise Resource Planning (SAP, Oracle, etc.)"),
    ("SCADA", "Supervisory Control and Data Acquisition"),
    ("PLC", "Programmable Logic Controller"),
    ("ISA-95", "International standard for enterprise-control system integration"),
])

# ============================================================
# WRITE FILE
# ============================================================
content = "".join(lines)

with open(FILE, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Written {FILE}")
print(f"Size: {len(content)} chars")
print(f"Lines: {len(lines)}")
