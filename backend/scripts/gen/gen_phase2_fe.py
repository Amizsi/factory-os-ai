"""
FactoryOS Phase 2 — Frontend Page Generator
Generates ~43 new frontend pages under factory/[id]/
"""
import os, shutil

OUTPUT = os.path.join("frontend", "src")

def w(path, content):
    full = os.path.join(OUTPUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  [OK] {path}")

def load(n):
    path = os.path.join(os.path.dirname(__file__), f"fe_parts/part_{n}.txt")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

# Ensure parts directory exists
os.makedirs("fe_parts", exist_ok=True)

# Generate all pages from part files
PAGES = [
    # PLC
    ("app/factory/[id]/plcs/page.tsx", "PLC_LIST"),
    ("app/factory/[id]/plcs/[plcId]/page.tsx", "PLC_DETAIL"),
    ("app/factory/[id]/plcs/new/page.tsx", "PLC_NEW"),
    ("app/factory/[id]/plcs/[plcId]/tags/page.tsx", "PLC_TAGS"),
    ("app/factory/[id]/plcs/[plcId]/alarms/page.tsx", "PLC_ALARMS"),
    ("app/factory/[id]/plcs/[plcId]/monitoring/page.tsx", "PLC_MONITORING"),
    ("app/factory/[id]/tags/page.tsx", "TAG_BROWSER"),
    ("app/factory/[id]/tags/[tagId]/page.tsx", "TAG_DETAIL"),
    ("app/factory/[id]/tags/[tagId]/analyze/page.tsx", "TAG_ANALYZE"),
    ("app/factory/[id]/tags/groups/page.tsx", "TAG_GROUPS"),
    # Forms
    ("app/factory/[id]/forms/page.tsx", "FORMS_LIST"),
    ("app/factory/[id]/forms/[formId]/builder/page.tsx", "FORM_BUILDER"),
    ("app/factory/[id]/forms/[formId]/submissions/page.tsx", "FORM_SUBMISSIONS"),
    ("app/factory/[id]/forms/[formId]/analyze/page.tsx", "FORM_ANALYZE"),
    ("app/factory/[id]/forms/new/page.tsx", "CREATE_FORM"),
    # Data
    ("app/factory/[id]/data/page.tsx", "DATA_EXPLORER"),
    ("app/factory/[id]/data/datasets/page.tsx", "DATASETS_PAGE"),
    ("app/factory/[id]/data/sources/page.tsx", "DATA_SOURCES"),
    ("app/factory/[id]/data/warehouse/page.tsx", "WAREHOUSE_PAGE"),
    ("app/factory/[id]/data/queries/page.tsx", "QUERIES_PAGE"),
    # Analysis
    ("app/factory/[id]/analyze/page.tsx", "ANALYSIS_HUB"),
    ("app/factory/[id]/analyze/pivot/page.tsx", "PIVOT_PAGE"),
    ("app/factory/[id]/analyze/chart/page.tsx", "CHART_BUILDER"),
    ("app/factory/[id]/analyze/formula/page.tsx", "FORMULA_BUILDER"),
    ("app/factory/[id]/analyze/new/page.tsx", "NEW_ANALYSIS"),
    ("app/factory/[id]/analyze/[analysisId]/page.tsx", "ANALYSIS_VIEW"),
    ("app/factory/[id]/analyze/[analysisId]/edit/page.tsx", "ANALYSIS_EDIT"),
    # Dashboards
    ("app/factory/[id]/dashboards/page.tsx", "DASHBOARDS_LIST"),
    ("app/factory/[id]/dashboards/builder/page.tsx", "DASHBOARD_BUILDER"),
    ("app/factory/[id]/dashboards/[dashboardId]/page.tsx", "DASHBOARD_VIEW"),
    ("app/factory/[id]/dashboards/[dashboardId]/edit/page.tsx", "DASHBOARD_EDIT"),
    ("app/factory/[id]/dashboards/[dashboardId]/fullscreen/page.tsx", "DASHBOARD_FULLSCREEN"),
    ("app/factory/[id]/dashboards/templates/page.tsx", "DASHBOARD_TEMPLATES"),
    # Monitoring
    ("app/factory/[id]/monitoring/page.tsx", "MONITORING_CENTER"),
    ("app/factory/[id]/monitoring/live/page.tsx", "MONITORING_LIVE"),
    ("app/factory/[id]/monitoring/alarms/page.tsx", "MONITORING_ALARMS"),
    ("app/factory/[id]/monitoring/health/page.tsx", "MONITORING_HEALTH"),
    ("app/factory/[id]/monitoring/performance/page.tsx", "MONITORING_PERFORMANCE"),
    # Reports
    ("app/factory/[id]/reports/page.tsx", "REPORTS_LIST"),
    ("app/factory/[id]/reports/[reportId]/page.tsx", "REPORT_VIEW"),
    ("app/factory/[id]/reports/[reportId]/schedule/page.tsx", "REPORT_SCHEDULE"),
    ("app/factory/[id]/reports/new/page.tsx", "REPORT_NEW"),
]

generated = 0
errors = []
for path, part_name in PAGES:
    try:
        content = load(part_name)
        w(path, content)
        generated += 1
    except FileNotFoundError:
        errors.append(f"Missing part: {part_name}")
        print(f"  [MISSING] {part_name}")

print(f"\n=== Generated {generated}/{len(PAGES)} pages ===")
if errors:
    print(f"Missing parts: {', '.join(errors)}")
