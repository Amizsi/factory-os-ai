# FactoryOS Phase 5 — AI Analytics Engine
## Industrial Decision Intelligence Platform — Architecture Document

> **Version:** 1.0  
> **Status:** Draft  
> **Date:** 2026-07-29  
> **Team:** Enterprise AI Architect, Business Intelligence Architect, Data Scientist, ML Engineer, LLM Architect, Data Warehouse Architect, Industrial Engineer, MES Consultant, BI Consultant, Backend Architect, Frontend Architect, Database Architect, UI/UX Lead, Security Architect, Product Manager

---

## Table of Contents

1. [AI Engine Architecture](#1-ai-engine-architecture)
2. [BI Engine Architecture](#2-bi-engine-architecture)
3. [Data Warehouse Design](#3-data-warehouse-design)
4. [AI Provider Manager](#4-ai-provider-manager)
5. [AI Copilot](#5-ai-copilot)
6. [Pages Design](#6-pages-design)
7. [UI/UX Design](#7-uiux-design)
8. [Database & ERD](#8-database--erd)
9. [Backend Design](#9-backend-design)
10. [Frontend Design](#10-frontend-design)
11. [Export Center](#11-export-center)
12. [Report Engine](#12-report-engine)
13. [Analytics Engine](#13-analytics-engine)
14. [Dashboard Engine](#14-dashboard-engine)
15. [API Design](#15-api-design)
16. [Security](#16-security)
17. [Performance](#17-performance)
18. [Development Standards](#18-development-standards)
19. [Roadmap](#19-roadmap)

---

## 1. AI Engine Architecture

### 1.1 Overview

FactoryOS AI Engine is a **dual-engine system** consisting of:

| Engine | Type | Location | Speed | Use Case |
|--------|------|----------|-------|----------|
| **Internal Analytics Engine** | Deterministic | In-server (Python/Numpy/Scipy) | Milliseconds | Summary, stats, aggregation, correlation, trend, forecast |
| **AI Analytics Engine** | Generative | External AI Providers | Seconds | NLP, reasoning, prediction, root cause, recommendation |

### 1.2 Internal Analytics Engine

```
┌─────────────────────────────────────────────────────┐
│              Internal Analytics Engine               │
│                                                     │
│  ┌─────────────────────────────────────────────┐   │
│  │           Analytics Pipeline                │   │
│  │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────────┐  │   │
│  │  │Fetch │→│Filter│→│Aggr. │→│Transform │  │   │
│  │  └──────┘ └──────┘ └──────┘ └──────────┘  │   │
│  │       ↓                                    │   │
│  │  ┌────────────────────────────────────┐    │   │
│  │  │        Analysis Functions           │    │   │
│  │  │  Stats   │  Trend  │  Forecast      │    │   │
│  │  │  Corr     │  Dist   │  Outlier      │    │   │
│  │  │  Season   │  Pivot  │  Benchmark    │    │   │
│  │  └────────────────────────────────────┘    │   │
│  └─────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

**Supported Analysis Operations (32 types):**

| Category | Operations |
|----------|-----------|
| Summary | sum, count, avg, median, min, max, std, var |
| Statistics | distribution, percentile, confidence_interval, z_score |
| Aggregation | group_by, rollup, cube, pivot |
| Comparison | compare, benchmark, variance, ratio |
| Ranking | rank, top_n, bottom_n, percentile_rank |
| Trend | linear_trend, moving_average, growth_rate, decline_rate |
| Forecast | simple_forecast, seasonal_forecast, holt_winters |
| Detection | outlier, anomaly, seasonality, change_point |
| Relations | correlation, cross_analysis, drill_down, drill_through |

**Implementation:** Pure Python using `numpy`, `scipy`, `statsmodels`. No external AI dependency. Runs in the same Django process via a dedicated `AnalyticsService` class.

### 1.3 AI Analytics Engine

```
┌─────────────────────────────────────────────────────────────┐
│                    AI Analytics Engine                      │
│                                                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐             │
│  │  NL Parser│→│  Intent  │→│  Context      │             │
│  │  (Persian │  │  Router  │  │  Builder      │             │
│  │   + Eng)  │  └──────────┘  └──────┬───────┘             │
│  └──────────┘         │              │                      │
│                        ↓              ↓                     │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              AI Provider Manager                    │  │
│  │  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐       │  │
│  │  │OpenAI  │ │Claude  │ │Gemini  │ │Ollama  │ ...   │  │
│  │  └────────┘ └────────┘ └────────┘ └────────┘       │  │
│  └──────────────────────────────────────────────────────┘  │
│                         ↓                                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            Response Processor                       │  │
│  │  ┌─────────┐ ┌──────────┐ ┌──────────────┐         │  │
│  │  │Structure│→│Explain   │→│Format Output │         │  │
│  │  └─────────┘ └──────────┘ └──────────────┘         │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 1.4 NL-to-Analytics Pipeline

```
User Query (Persian/English)
    │
    ▼
┌─────────────────┐
│  NL Parser      │  ← Intent classification + entity extraction
│  - Intent:      │     analyze, compare, predict, explain, chart
│  - Entities:    │     line_2, shift_a, machine_x, kpi_oee
│  - Timeframe:   │     today, this_week, last_month, q1_2026
│  - Metrics:     │     efficiency, waste, energy, downtime
└────────┬────────┘
         ▼
┌─────────────────┐
│  Context Builder│  ← Enrich with user role, factory, permissions
│  - User factory │
│  - Page context │
│  - Data access  │
│  - History      │
└────────┬────────┘
         ▼
┌─────────────────┐
│  Tool Selector  │  ← Decide execution path
│  - Internal     │     Simple stats/aggregation
│  - AI Provider  │     Complex reasoning/NLP
│  - Hybrid       │     Fetch data + AI explains
└────────┬────────┘
         ▼
┌─────────────────┐
│  Executor       │  ← Run analysis, generate response
│  - Execute SQL  │
│  - Run analysis │
│  - Call AI      │
│  - Format chart │
│  - Explain      │
└────────┬────────┘
         ▼
    Response + Visualization + Explanation
```

---

## 2. BI Engine Architecture

### 2.1 Overview

The BI Engine provides **self-service business intelligence** capabilities:

- Drag-and-drop dashboard builder
- Ad-hoc chart creation
- Pivot tables
- Data exploration
- Scheduled reports
- Interactive filtering

### 2.2 BI Layer Stack

```
┌─────────────────────────────────────────────────────┐
│                   BI Engine                         │
├─────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────┐ │
│  │           Query Layer                          │ │
│  │  SQL Generator  │  MDX Parser  │  Cache        │ │
│  └────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────┐ │
│  │         OLAP Engine                            │ │
│  │  Aggregations │  Hierarchies │  Time Series   │ │
│  └────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────┐ │
│  │        Visualization Layer                     │ │
│  │  Chart Engine  │  Table Engine  │  Pivot      │ │
│  └────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────┐ │
│  │        Export Layer                            │ │
│  │  PDF  │  Excel  │  PNG  │  HTML  │  PPTX      │ │
│  └────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────┘
```

### 2.3 OLAP Cubes

Pre-defined OLAP cubes for common factory analytics:

| Cube Name | Dimensions | Measures |
|-----------|-----------|----------|
| `production_cube` | time, line, shift, product, operator | output, cycle_time, downtime |
| `quality_cube` | time, line, product, batch | defect_rate, yield, scrap |
| `maintenance_cube` | time, machine, type, technician | mtbf, mttr, downtime |
| `energy_cube` | time, line, machine, meter | consumption, cost, peak |
| `kpi_cube` | time, line, kpi_type, department | actual, target, variance |

### 2.4 BI Widgets

Reusable widget types for dashboards:

```
Widget Types:
├── Chart: line, bar, column, area, pie, donut, scatter, bubble, heatmap, radar, gauge, funnel
├── Table: data_table, pivot_table, summary_table, cross_table
├── Stat: metrics_card, gauge, progress_bar, ring, sparkline
├── Text: title, description, markdown, html
├── Filter: dropdown, date_range, checkbox, slider, search
├── Media: image, video, iframe
└── AI: ai_insight, ai_summary, ai_chart, ai_explanation
```

---

## 3. Data Warehouse Design

### 3.1 Architecture

```
┌────────────────────────────────────────────────────────────┐
│                   Data Warehouse                           │
├────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────┐  │
│  │            Presentation Layer (Marts)                │  │
│  │  production_mart  │  quality_mart  │  ...            │  │
│  └──────────────────────────┬───────────────────────────┘  │
│                             │                               │
│  ┌──────────────────────────▼───────────────────────────┐  │
│  │            Dimensional Layer (Star Schema)           │  │
│  │  fact_production    │  dim_time    │  dim_product    │  │
│  │  fact_quality       │  dim_line    │  dim_machine    │  │
│  │  fact_downtime      │  dim_shift   │  dim_operator   │  │
│  │  fact_energy        │  dim_date    │  dim_location   │  │
│  └──────────────────────────┬───────────────────────────┘  │
│                             │                               │
│  ┌──────────────────────────▼───────────────────────────┐  │
│  │             Staging Layer (ODS)                      │  │
│  │  stg_phases_[1-4]_tables                             │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 Fact Tables

| Fact Table | Grain | Measures |
|-----------|-------|----------|
| `fact_production` | per batch per line per shift | qty_produced, qty_rejected, cycle_time, setup_time |
| `fact_downtime` | per event per machine | duration, category, reason |
| `fact_quality` | per inspection per batch | inspected, passed, failed, defect_type |
| `fact_energy` | per hour per meter | kwh, cost, peak_demand, power_factor |
| `fact_attendance` | per employee per day | present, absent, late, overtime |
| `fact_maintenance` | per work order per machine | labor_hours, parts_cost, downtime |
| `fact_alarm` | per event per source | severity, duration, response_time |
| `fact_kpi` | per kpi per period | actual, target, score, weight |

### 3.3 Dimension Tables

| Dimension Table | Attributes |
|---------------|-----------|
| `dim_date` | date, year, quarter, month, week, day, day_of_week, is_holiday, is_weekend |
| `dim_time` | time, hour, minute, shift, period |
| `dim_factory` | company, site, building, floor, hall |
| `dim_line` | line_id, line_name, line_type, department, status |
| `dim_machine` | machine_id, machine_name, type, model, group, line_id |
| `dim_product` | product_id, product_name, category, family, unit |
| `dim_operator` | operator_id, name, skill, shift_preference |
| `dim_shift` | shift_id, name, start_time, end_time, type |
| `dim_kpi` | kpi_id, name, category, formula, unit, target |
| `dim_reason` | reason_id, category, sub_category, description |

### 3.4 Materialized Views

Pre-computed aggregates for high-performance queries:

```sql
-- Hourly production aggregation
CREATE MATERIALIZED VIEW mv_production_hourly AS
SELECT date_trunc('hour', timestamp) AS hour,
       line_id, product_id, shift_id,
       SUM(qty_produced) AS total_produced,
       SUM(qty_rejected) AS total_rejected,
       AVG(cycle_time) AS avg_cycle_time
FROM fact_production
GROUP BY 1, 2, 3, 4;

-- Daily OEE calculation
CREATE MATERIALIZED VIEW mv_oee_daily AS
SELECT date, line_id,
       availability, performance, quality,
       (availability * performance * quality) AS oee
FROM (
    -- subquery for OEE components
) AS oee_calc;
```

### 3.5 Data Refresh Strategy

| Level | Refresh | Method |
|-------|---------|--------|
| Staging | Real-time / Near-real-time | CDC triggers, Kafka |
| Fact tables | Every 5-15 min | Incremental UPSERT |
| Materialized Views | Every 30-60 min | REFRESH MATERIALIZED VIEW CONCURRENTLY |
| OLAP Cubes | Every hour | Full rebuild |
| Dashboards | On-demand + Cache | Redis TTL 5 min |

---

## 4. AI Provider Manager

### 4.1 Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   AI Provider Manager                      │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Provider Registry                       │  │
│  │  Dynamic list of configured providers                │  │
│  │  Stored in DB (ai_providers table)                   │  │
│  └──────────────────────┬───────────────────────────────┘  │
│                         ▼                                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Router / Load Balancer                  │  │
│  │  Strategy: priority │ round_robin │ latency │ cost   │  │
│  │  Features: fallback │ retry │ circuit_breaker       │  │
│  └──────────────────────┬───────────────────────────────┘  │
│                         ▼                                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           Provider Adapters                          │  │
│  │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐     │  │
│  │  │OpenAI│ │Claude│ │Gemini│ │Deep‑ │ │Ollama│     │  │
│  │  │      │ │      │ │      │ │Seek  │ │      │     │  │
│  │  └──────┘ └──────┘ └──────┘ └──────┘ └──────┘     │  │
│  │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐     │  │
│  │  │Azure │ │Groq  │ │HF    │ │Local │ │...   │     │  │
│  │  └──────┘ └──────┘ └──────┘ └──────┘ └──────┘     │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 4.2 Provider Model

```json
{
  "id": "uuid",
  "name": "openai-gpt4",
  "provider_type": "openai",
  "base_url": "https://api.openai.com/v1",
  "api_key_encrypted": "aes256_encrypted_value",
  "models": ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo"],
  "default_model": "gpt-4-turbo",
  "version": "2024-02",
  "region": "us-east",
  "cost_per_1k_input": 0.01,
  "cost_per_1k_output": 0.03,
  "priority": 1,
  "is_fallback": false,
  "retry_count": 3,
  "retry_delay_ms": 1000,
  "quota_limit": 1000000,
  "quota_period": "monthly",
  "rate_limit_rpm": 500,
  "rate_limit_tpm": 100000,
  "health_check_url": null,
  "health_check_interval": 300,
  "status": "active",
  "is_active": true,
  "created_at": "...",
  "updated_at": "..."
}
```

### 4.3 Failover Strategy

```
Request → Provider 1 (Priority 1)
  ↓ Success → Return Response
  ↓ Error / Timeout / Rate Limit
    → Provider 1 Retry (up to N times)
      ↓ Still Failing
      → Provider 2 (Priority 2, Fallback)
        ↓ Success → Return Response
        ↓ Error → Provider 3 ...
          ↓ All Failed → Return error with "All providers unavailable"
```

**Health Check:** Every provider is health-checked every 5 minutes. Unhealthy providers are automatically marked inactive until they pass a subsequent check.

### 4.4 Supported Providers

| Provider | Type | Models |
|----------|------|--------|
| OpenAI | Cloud | GPT-4, GPT-4 Turbo, GPT-3.5 |
| Anthropic (Claude) | Cloud | Claude 3 Opus/Sonnet/Haiku |
| Google Gemini | Cloud | Gemini Pro, Gemini Ultra |
| DeepSeek | Cloud | DeepSeek V2, DeepSeek Coder |
| Qwen (Alibaba) | Cloud | Qwen 2, Qwen 2.5 |
| Mistral AI | Cloud | Mistral Large, Small |
| Meta Llama | Cloud / Self-hosted | Llama 3, 3.1 |
| Ollama | Local | Any Ollama-hosted model |
| Azure OpenAI | Cloud (Azure) | GPT-4, GPT-4o |
| OpenRouter | Cloud (Aggregator) | Multiple models |
| Together AI | Cloud | Multiple open models |
| Groq | Cloud | Llama 3, Mixtral (fast) |
| HuggingFace | Cloud / Self-hosted | 100k+ models |
| Local Models | On-premise | VLLM, TGI, Triton |

---

## 5. AI Copilot

### 5.1 Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    AI Copilot                              │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────┐  │
│  │            Session Manager                          │  │
│  │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────────┐          │  │
│  │  │State │ │Memory│ │Context│ │History   │          │  │
│  │  └──────┘ └──────┘ └──────┘ └──────────┘          │  │
│  └──────────────────────┬───────────────────────────────┘  │
│                         ▼                                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            Intent Router                             │  │
│  │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────────┐ │  │
│  │  │Chat  │ │Query │ │Chart │ │Report│ │Dashboard │ │  │
│  │  │      │ │Data  │ │      │ │     │ │          │ │  │
│  │  └──────┘ └──────┘ └──────┘ └──────┘ └──────────┘ │  │
│  └──────────────────────────────────────────────────────┘  │
│                         ▼                                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            Tool Executor                             │  │
│  │  tools: query_db, run_analysis, generate_chart,     │  │
│  │  create_dashboard, send_notification, export_data,  │  │
│  │  create_kpi, generate_report, explain_result        │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 5.2 Copilot Features

| Feature | Description |
|---------|-------------|
| **Chat** | Conversational interface in Persian/English |
| **Search** | Global search across all platform data |
| **Analyze** | Run analytics on any dataset |
| **Explain** | Explain any KPI, chart, or data point |
| **Guide** | Help users navigate and use features |
| **Build Dashboard** | Create dashboards via natural language |
| **Build KPI** | Create KPI definitions via conversation |
| **Build Chart** | Generate charts from descriptions |
| **Build Report** | Generate reports from descriptions |
| **Build Formula** | Create calculation formulas via NL |
| **Build Rule** | Create alert/action rules via NL |
| **Build Workflow** | Generate workflow definitions |
| **Build Notification** | Create notification rules |
| **Generate SQL** | Convert natural language to SQL |
| **Generate Filter** | Create filters from descriptions |

### 5.3 Context Awareness

The Copilot knows:
- **Which page** the user is on (route context)
- **Which entity** is being viewed (machine, line, factory)
- **User role & permissions** (what data they can access)
- **Conversation history** (multi-turn context)
- **Factory context** (which factory, site, line)
- **Time context** (current shift, date, period)

### 5.4 Copilot UI

```
┌──────────────────────────────────────────┐
│  Floating AI Assistant Button (右下)     │
├──────────────────────────────────────────┤
│  ┌────────────────────────────────────┐  │
│  │  Copilot Panel (Slide-in)         │  │
│  │                                    │  │
│  │  ┌──────────────────────────────┐  │  │
│  │  │ User: چرا راندمان خط ۲ کم شده│  │  │
│  │  └──────────────────────────────┘  │  │
│  │  ┌──────────────────────────────┐  │  │
│  │  │ AI: تحلیل کردم...            │  │  │
│  │  │    • ضایعات ۱۵٪ افزایش داشته  │  │  │
│  │  │    • کوره ۳ توقف مکرر داشته  │  │  │
│  │  │    • [نمودار] [گزارش] [جزئیات]│  │  │
│  │  └──────────────────────────────┘  │  │
│  │  ┌──────────────────────────────┐  │  │
│  │  │ [Input box] 💬 📎 🎤        │  │  │
│  │  └──────────────────────────────┘  │  │
│  └────────────────────────────────────┘  │
└──────────────────────────────────────────┘
```

---

## 6. Pages Design

### 6.1 Page Inventory

All new pages under `factory/[id]/ai/` namespace:

| Route | Page | Description |
|-------|------|-------------|
| `ai/` | AI Dashboard | Main AI analytics dashboard |
| `ai/analytics` | Analytics Center | Internal analytics interface |
| `ai/analytics/[id]` | Analysis Detail | View specific analysis |
| `ai/copilot` | Copilot Full Page | Full-page copilot interface |
| `ai/chats` | Chat History | All AI conversations |
| `ai/chats/[id]` | Chat Detail | Single conversation |
| `ai/providers` | Provider Manager | Manage AI providers |
| `ai/providers/new` | Add Provider | Configure new provider |
| `ai/providers/[id]` | Provider Detail | Provider settings |
| `ai/models` | Models | Available models |
| `ai/datasets` | Datasets | Data warehouse datasets |
| `ai/datasets/[id]` | Dataset Detail | Dataset preview & query |
| `ai/predictions` | Predictions | All prediction models |
| `ai/predictions/new` | New Prediction | Create prediction |
| `ai/rca` | Root Cause Analysis | RCA dashboard |
| `ai/rca/[id]` | RCA Detail | Analysis result |
| `ai/export` | Export Center | Universal export |
| `ai/export/templates` | Export Templates | Saved templates |
| `ai/reports` | Reports | Generated reports |
| `ai/reports/[id]` | Report Detail | View report |
| `ai/search` | Global Search | Search results page |

Global overrides (AI everywhere):
- Every existing page gets an AI button that opens the copilot with page context

### 6.2 Page: AI Dashboard

```
┌─────────────────────────────────────────────────────────────┐
│ 🧠 AI Analytics Center                    [New Chat] [⚙️]  │
├─────────────────────────────────────────────────────────────┤
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌────┐ │
│ │ تحلیل امروز  │ │ پیش‌بینی‌ها   │ │ RCA فعال     │ │موفق│ │
│ │ ۲۴۷ عدد     │ │ ۸ مدل       │ │ ۳ تحلیل     │ │۹۸٪ │ │
│ └──────────────┘ └──────────────┘ └──────────────┘ └────┘ │
├─────────────────────────────────────────────────────────────┤
│ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│ │📊 تحلیل  │ │🤖 Copilot│ │🎯 پیش‌بینی│ │🔍 RCA   │      │
│ │داخلی     │ │          │ │         │ │         │      │
│ └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│ │📄 گزارشات│ │📦 خروجی  │ │🗄 دیتاست │ │⚡Provider│      │
│ └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
├─────────────────────────────────────────────────────────────┤
│  آخرین تحلیل‌های هوشمند                                     │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ امروز ۱۴:۳۲ - تحلیل راندمان خط ۲ - کاهش ۱۲٪          │  │
│  │ امروز ۱۳:۱۵ - پیش‌بینی مصرف انرژی - هفته آینده       │  │
│  │ امروز ۱۱:۴۰ - RCA توقف کوره ۳ - خرابی بلبرینگ       │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 6.3 Page: Analytics Center

```
┌─────────────────────────────────────────────────────────────┐
│ 📊 Analytics Center                     [New Analysis] [⚙️]│
├─────────────────────────────────────────────────────────────┤
│ ┌─ Data Source ─────────────────────────────────────────┐  │
│ │ Dataset: production_facts  │  Filter: line=2          │  │
│ │ Time Range: [Last 7 days ▼] │  Group By: [shift ▼]   │  │
│ └────────────────────────────────────────────────────────┘  │
│ ┌─ Analysis Type ───────────────────────────────────────┐  │
│ │ [Summary] [Stats] [Trend] [Correlation] [Outlier]    │  │
│ │ [Forecast] [Distribution] [Compare] [Pivot]          │  │
│ └────────────────────────────────────────────────────────┘  │
│ ┌─ Results ─────────────────────────────────────────────┐  │
│ │  ┌────────────────────────────────────────────────┐   │  │
│ │  │  [Chart Area - dynamically selected]           │   │  │
│ │  └────────────────────────────────────────────────┘   │  │
│ │  ┌────────────────────────────────────────────────┐   │  │
│ │  │  Table: Summary Statistics                     │   │  │
│ │  │  ┌──────┬──────┬──────┬──────┬──────┬──────┐  │   │  │
│ │  │  │Shift │ Count│ Avg  │ Min  │ Max  │ Std  │  │   │  │
│ │  │  ├──────┼──────┼──────┼──────┼──────┼──────┤  │   │  │
│ │  │  │ A    │ 120  │ 85.3 │ 72   │ 98   │ 6.2  │  │   │  │
│ │  │  │ B    │ 118  │ 79.1 │ 65   │ 95   │ 8.5  │  │   │  │
│ │  │  └──────┴──────┴──────┴──────┴──────┴──────┘  │   │  │
│ │  └────────────────────────────────────────────────┘   │  │
│ └────────────────────────────────────────────────────────┘  │
│ [Export] [Share] [AI Explain] [Add to Dashboard]           │
└─────────────────────────────────────────────────────────────┘
```

### 6.4 Page: Provider Manager

```
┌─────────────────────────────────────────────────────────────┐
│ ⚡ AI Provider Manager                    [+ Add Provider] │
├─────────────────────────────────────────────────────────────┤
│ ┌──────────────────────────────────────────────────────────┐│
│ │ Provider      │ Status │ Model      │ Cost   │ Priority ││
│ ├──────────────────────────────────────────────────────────┤│
│ │ OpenAI GPT-4  │ ✅     │ gpt-4-turbo│ $0.01  │ 1        ││
│ │ Claude 3      │ ✅     │ opus       │ $0.015 │ 2        ││
│ │ Gemini Pro    │ ❌     │ gemini-pro │ $0.005 │ 3        ││
│ │ Ollama Local  │ ✅     │ llama3     │ $0     │ 4        ││
│ └──────────────────────────────────────────────────────────┘│
│                                                             │
│ Provider Usage (Last 30 Days)                               │
│ ┌──────────────────────────────────────────────────────────┐│
│ │ ████████████████████ OpenAI 65%                          ││
│ │ ████████████ Claude 25%                                  ││
│ │ ████ Gemini 8%                                           ││
│ │ ██ Local 2%                                              ││
│ └──────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

### 6.5 Page: Predictions

```
┌─────────────────────────────────────────────────────────────┐
│ 🎯 Predictive Analytics                    [+ New Model]   │
├─────────────────────────────────────────────────────────────┤
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌────┐ │
│ │فعال          ││دقت متوسط     ││پیش‌بینی امروز ││آخرین│ │
│ │۸ مدل         ││۸۷.۳٪        ││۱۲۴ واحد     ││ساعت │ │
│ └──────────────┘ └──────────────┘ └──────────────┘ └────┘ │
├─────────────────────────────────────────────────────────────┤
│ ┌─ Active Models ────────────────────────────────────────┐  │
│ │ Production Forecast ▰▰▰▰▰▰▰▰▱▱ 87%  [View] [Retrain]  │  │
│ │ Energy Prediction  ▰▰▰▰▰▰▰▱▱▱ 76%  [View] [Retrain]  │  │
│ │ Quality Prediction ▰▰▰▰▰▰▰▰▰▱ 92%  [View] [Retrain]  │  │
│ │ Maintenance Needs ▰▰▰▰▰▰▰▱▱▱ 73%  [View] [Retrain]  │  │
│ └────────────────────────────────────────────────────────┘  │
│                                                             │
│ ┌─ Production Forecast ──────────────────────────────────┐  │
│ │  ┌──────────────────────────────────────────────────┐  │  │
│ │  │  [Line Chart: Actual vs Predicted]               │  │  │
│ │  └──────────────────────────────────────────────────┘  │  │
│ │  Predicted: 1,247 units (±5.2%)  |  Actual: 1,198    │  │
│ └────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 6.6 Page: Root Cause Analysis

```
┌─────────────────────────────────────────────────────────────┐
│ 🔍 Root Cause Analysis                       [+ New RCA]   │
├─────────────────────────────────────────────────────────────┤
│ Problem: کاهش راندمان خط ۲ در شیفت A                        │
│ ┌─ Analysis ────────────────────────────────────────────┐  │
│ │                                                        │  │
│ │  5 Whys:                                               │  │
│ │  ┌── Why? راندمان خط ۲ کاهش یافته؟                     │  │
│ │  │  └── Because: توقف مکرر ماشین ۴                     │  │
│ │  │     └── Why? ماشین ۴ توقف داشته؟                    │  │
│ │  │        └── Because: بلبرینگ کوره آسیب دیده          │  │
│ │  │           └── Why? بلبرینگ آسیب دیده؟               │  │
│ │  │              └── Because: عدم روغن‌کاری به موقع     │  │
│ │  │                 └── Why? روغن‌کاری نشده؟            │  │
│ │  │                    └── Because: نت برنامه‌ریزی نشده │  │
│ │  └── Root Cause: عدم برنامه نت پیشگیرانه برای کوره ۳  │  │
│ │                                                        │  │
│ │  Fishbone Diagram: [View]                              │  │
│ │  Correlation Matrix: [View]                            │  │
│ │  Timeline Analysis: [View]                             │  │
│ │                                                        │  │
│ │  AI Recommendation:                                     │  │
│ │  → برنامه نت پیشگیرانه برای کوره ۳ تنظیم شود           │  │
│ │  → سنسور ارتعاش روی بلبرینگ نصب شود                    │  │
│ │  → هشدار دمای کوره به شیفت A اضافه شود                 │  │
│ └────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 6.7 Page: Export Center

```
┌─────────────────────────────────────────────────────────────┐
│ 📦 Export Center                                           │
├─────────────────────────────────────────────────────────────┤
│ ┌─ Source ─────────────────────────────────────────────┐   │
│ │ [Select what to export ▼]                            │   │
│ │  📊 Current Dashboard                                │   │
│ │  📈 Current Chart                                    │   │
│ │  📋 Current Table                                    │   │
│ │  📄 Analytics Result                                 │   │
│ │  🗄 Dataset                                          │   │
│ │  📑 Report                                           │   │
│ └────────────────────────────────────────────────────────┘  │
│ ┌─ Format ─────────────────────────────────────────────┐   │
│ │ [PDF] [Excel] [CSV] [Word] [PPT] [HTML] [JSON] [PNG] │   │
│ │ [SVG] [Markdown] [SQL] [ZIP] [Print]                │   │
│ └────────────────────────────────────────────────────────┘  │
│ ┌─ Options ────────────────────────────────────────────┐   │
│ │ Template: [Executive Summary ▼]                     │   │
│ │ Orientation: [Portrait] [Landscape]                 │   │
│ │ Size: [A4] [A3] [Letter] [Custom]                   │   │
│ │ Include: ☑ Charts  ☑ Tables  ☑ AI Analysis         │   │
│ └────────────────────────────────────────────────────────┘  │
│ [Export Now] [Schedule...] [Share...] [Save Template]       │
└─────────────────────────────────────────────────────────────┘
```

### 6.8 Page: AI Chat History

```
┌─────────────────────────────────────────────────────────────┐
│ 💬 AI Chat History                                         │
├─────────────────────────────────────────────────────────────┤
│ Search: [───────────────────────────────────] 🔍            │
├─────────────────────────────────────────────────────────────┤
│ ┌────────────────────────────────────────────────────────┐  │
│ │ 📅 امروز                                               │  │
│ │ ۱۴:۳۲ │ تحلیل راندمان خط ۲ │ ۲ دقیقه │ تولید          │  │
│ │ ۱۳:۱۵ │ پیش‌بینی انرژی     │ ۵ دقیقه │ انرژی          │  │
│ │ ۱۱:۴۰ │ RCA توقف کوره ۳   │ ۸ دقیقه │ تعمیرات        │  │
│ ├────────────────────────────────────────────────────────┤  │
│ │ 📅 دیروز                                               │  │
│ │ ۱۶:۰۰ │ ساخت داشبورد تولید │ ۳ دقیقه │ تولید          │  │
│ │ ۱۰:۲۲ │ تحلیل کیفی شیفت B │ ۴ دقیقه │ کیفیت          │  │
│ └────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## 7. UI/UX Design

### 7.1 Design Principles

| Principle | Description |
|-----------|-------------|
| **Copilot-First** | AI assistant is always accessible, floating on every page |
| **Context-Aware** | UI adapts to user role, factory, current page |
| **Glassmorphism** | Frosted glass panels, subtle backdrop blur |
| **Micro-Interactions** | Every action has a meaningful animation |
| **RTL True** | Full Persian RTL with proper typography |
| **Progressive** | Start simple, reveal complexity gradually |
| **Consistent** | Unified design language across all components |

### 7.2 Color System

```
Primary:    #2563EB (Blue-600)
Secondary:  #1E293B (Slate-800)
Accent:     #F59E0B (Amber-500)
Success:    #10B981 (Emerald-500)
Warning:    #F59E0B (Amber-500)
Danger:     #EF4444 (Red-500)
Info:       #3B82F6 (Blue-500)

AI Brand:   #8B5CF6 (Violet-500)
AI Gradient: #2563EB → #8B5CF6

Surface:    #0F172A (Slate-900) [Dark]
            #FFFFFF (White) [Light]
Surface 2:  #1E293B (Slate-800) [Dark]
            #F8FAFC (Slate-50) [Light]

Glass:      rgba(30, 41, 59, 0.7) backdrop-blur-xl
```

### 7.3 Typography

```css
/* Persian */
--font-primary: 'Vazirmatn', 'IRANSans', system-ui;
/* English/Mono */
--font-mono: 'JetBrains Mono', 'Fira Code', monospace;

/* Headings */
h1: text-3xl font-bold tracking-tight
h2: text-2xl font-semibold
h3: text-xl font-medium

/* Body */
body: text-sm leading-relaxed
small: text-xs text-muted-foreground
```

### 7.4 AI Components

| Component | Description |
|-----------|-------------|
| `AICopilotFAB` | Floating action button (right-bottom) with pulse animation |
| `AICopilotPanel` | Slide-in chat panel from right |
| `AIButton` | Sparkle icon button on data elements |
| `AIInsight` | Inline AI-generated insight card |
| `AIChart` | AI-suggested chart with explanation |
| `AISummary` | Text summary with confidence indicator |
| `AIBadge` | AI-powered tag (e.g., "AI Analyzed") |
| `AIInput` | Enhanced text input with context awareness |
| `AITooltip` | AI explanation on hover |
| `AICompare` | Side-by-side comparison with AI insights |

### 7.5 Micro-Interactions

| Element | Animation |
|---------|-----------|
| AI Button hover | Sparkle particles + subtle scale |
| Copilot open | Slide in from right + backdrop blur |
| AI thinking | Pulsing gradient bar |
| AI response | Typewriter effect |
| Export complete | Success checkmark + file download ripple |
| Chart render | Animate from bottom |
| Dashboard widget | Staggered fade-in |

---

## 8. Database & ERD

### 8.1 Core Tables

```sql
-- ────────────────────────────────────────────────
-- AI Engine Tables
-- ────────────────────────────────────────────────

-- AI Providers Configuration
CREATE TABLE ai_providers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    name VARCHAR(100) NOT NULL,
    provider_type VARCHAR(50) NOT NULL,  -- openai, claude, gemini, ollama, etc.
    base_url VARCHAR(500),
    api_key_encrypted TEXT,
    models JSONB DEFAULT '[]',
    default_model VARCHAR(100),
    version VARCHAR(50),
    region VARCHAR(100),
    cost_per_1k_input DECIMAL(10,6) DEFAULT 0,
    cost_per_1k_output DECIMAL(10,6) DEFAULT 0,
    priority INTEGER DEFAULT 0,
    is_fallback BOOLEAN DEFAULT false,
    retry_count INTEGER DEFAULT 3,
    retry_delay_ms INTEGER DEFAULT 1000,
    quota_limit BIGINT,
    quota_period VARCHAR(20) DEFAULT 'monthly',
    rate_limit_rpm INTEGER,
    rate_limit_tpm INTEGER,
    health_check_url VARCHAR(500),
    health_check_interval INTEGER DEFAULT 300,
    status VARCHAR(20) DEFAULT 'active',  -- active, inactive, error
    last_health_check TIMESTAMPTZ,
    last_health_check_ok BOOLEAN,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- AI Chat Sessions
CREATE TABLE ai_chat_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    user_id UUID REFERENCES users(id),
    factory_id UUID REFERENCES factories(id),
    title VARCHAR(200),
    context_page VARCHAR(200),        -- Current page when chat started
    context_entity_type VARCHAR(50),  -- machine, line, kpi, etc.
    context_entity_id UUID,
    total_messages INTEGER DEFAULT 0,
    total_tokens INTEGER DEFAULT 0,
    total_cost DECIMAL(12,6) DEFAULT 0,
    is_pinned BOOLEAN DEFAULT false,
    tags JSONB DEFAULT '[]',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- AI Chat Messages
CREATE TABLE ai_chat_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES ai_chat_sessions(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL,  -- user, assistant, system, tool
    content TEXT NOT NULL,
    intent VARCHAR(50),         -- query, analyze, chart, explain, predict
    provider_used VARCHAR(50),
    model_used VARCHAR(100),
    tokens_input INTEGER DEFAULT 0,
    tokens_output INTEGER DEFAULT 0,
    cost DECIMAL(12,6) DEFAULT 0,
    latency_ms INTEGER DEFAULT 0,
    data_sources JSONB DEFAULT '[]',
    charts JSONB DEFAULT '[]',
    files JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- AI Analyses
CREATE TABLE ai_analyses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    user_id UUID REFERENCES users(id),
    factory_id UUID REFERENCES factories(id),
    analysis_type VARCHAR(50) NOT NULL,  -- internal, ai, hybrid
    operation VARCHAR(50) NOT NULL,      -- summary, stats, trend, correlation, etc.
    data_source VARCHAR(100),
    dataset_id UUID,
    query_params JSONB DEFAULT '{}',
    result_summary TEXT,
    result_data JSONB,
    chart_config JSONB DEFAULT '{}',
    explanation TEXT,
    confidence DECIMAL(5,4),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Predictive Models
CREATE TABLE ai_predictive_models (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    name VARCHAR(200) NOT NULL,
    model_type VARCHAR(50) NOT NULL,  -- forecast, anomaly, classification, regression
    target_metric VARCHAR(100),
    features JSONB DEFAULT '[]',
    algorithm VARCHAR(100),
    training_params JSONB DEFAULT '{}',
    training_data_range JSONB DEFAULT '{}',
    accuracy DECIMAL(5,4),
    last_trained_at TIMESTAMPTZ,
    next_training_at TIMESTAMPTZ,
    is_active BOOLEAN DEFAULT true,
    version INTEGER DEFAULT 1,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Prediction Results
CREATE TABLE ai_predictions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_id UUID REFERENCES ai_predictive_models(id),
    tenant_id UUID REFERENCES tenants(id),
    factory_id UUID REFERENCES factories(id),
    prediction_date DATE NOT NULL,
    predicted_value DECIMAL(15,4),
    actual_value DECIMAL(15,4),
    lower_bound DECIMAL(15,4),
    upper_bound DECIMAL(15,4),
    confidence DECIMAL(5,4),
    features_used JSONB DEFAULT '{}',
    is_validated BOOLEAN DEFAULT false,
    validated_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Root Cause Analyses
CREATE TABLE ai_root_cause_analyses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    user_id UUID REFERENCES users(id),
    factory_id UUID REFERENCES factories(id),
    title VARCHAR(200) NOT NULL,
    problem_statement TEXT,
    entity_type VARCHAR(50),       -- machine, line, kpi, process
    entity_id UUID,
    time_range JSONB DEFAULT '{}',
    method VARCHAR(50) DEFAULT '5whys',  -- 5whys, fishbone, correlation, timeline
    analysis_data JSONB DEFAULT '{}',
    root_cause TEXT,
    findings JSONB DEFAULT '[]',
    recommendations JSONB DEFAULT '[]',
    confidence DECIMAL(5,4),
    status VARCHAR(20) DEFAULT 'completed',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ────────────────────────────────────────────────
-- Export & Report Tables
-- ────────────────────────────────────────────────

-- Export Logs
CREATE TABLE export_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    user_id UUID REFERENCES users(id),
    source_type VARCHAR(50) NOT NULL,     -- dashboard, chart, table, dataset, report
    source_id UUID,
    source_name VARCHAR(200),
    format VARCHAR(20) NOT NULL,          -- pdf, xlsx, csv, docx, pptx, etc.
    file_size BIGINT,
    file_path VARCHAR(500),
    status VARCHAR(20) DEFAULT 'completed',  -- completed, processing, failed
    error_message TEXT,
    options JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Report Templates
CREATE TABLE report_templates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    name VARCHAR(200) NOT NULL,
    template_type VARCHAR(50) NOT NULL,  -- executive, management, production, oee, etc.
    format VARCHAR(50) DEFAULT 'pdf',
    orientation VARCHAR(20) DEFAULT 'portrait',
    page_size VARCHAR(20) DEFAULT 'A4',
    sections JSONB DEFAULT '[]',
    styling_config JSONB DEFAULT '{}',
    is_system BOOLEAN DEFAULT false,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Scheduled Reports
CREATE TABLE report_schedules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    user_id UUID REFERENCES users(id),
    template_id UUID REFERENCES report_templates(id),
    name VARCHAR(200) NOT NULL,
    cron_expression VARCHAR(100),
    format VARCHAR(20),
    delivery_methods JSONB DEFAULT '[]',   -- [{type: "email", config: {...}}]
    filters JSONB DEFAULT '{}',
    is_active BOOLEAN DEFAULT true,
    last_run_at TIMESTAMPTZ,
    next_run_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Shared Links
CREATE TABLE share_links (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    user_id UUID REFERENCES users(id),
    source_type VARCHAR(50),
    source_id UUID,
    token VARCHAR(64) UNIQUE NOT NULL,
    password_hash VARCHAR(256),
    expires_at TIMESTAMPTZ,
    max_views INTEGER,
    current_views INTEGER DEFAULT 0,
    permissions VARCHAR(20) DEFAULT 'read',  -- read, edit
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ────────────────────────────────────────────────
-- Data Warehouse Tables
-- ────────────────────────────────────────────────

-- Dataset Definitions
CREATE TABLE dw_datasets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    name VARCHAR(200) NOT NULL,
    description TEXT,
    source_type VARCHAR(50) NOT NULL,  -- table, view, materialized_view, sql_query, api
    source_name VARCHAR(200),
    table_name VARCHAR(200),
    sql_query TEXT,
    columns JSONB DEFAULT '[]',
    row_count BIGINT,
    refresh_type VARCHAR(20) DEFAULT 'manual',  -- manual, scheduled, realtime
    refresh_interval INTEGER,
    last_refreshed_at TIMESTAMPTZ,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- OLAP Cube Definitions
CREATE TABLE dw_olap_cubes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID REFERENCES tenants(id),
    name VARCHAR(200) NOT NULL,
    fact_table VARCHAR(200) NOT NULL,
    dimensions JSONB DEFAULT '[]',
    measures JSONB DEFAULT '[]',
    hierarchies JSONB DEFAULT '[]',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### 8.2 Entity Relationship Diagram (Text)

```
tenants
  │
  ├── ai_providers
  ├── ai_chat_sessions ─── ai_chat_messages
  ├── ai_analyses
  ├── ai_predictive_models ─── ai_predictions
  ├── ai_root_cause_analyses
  │
  ├── export_logs
  ├── report_templates ─── report_schedules
  ├── share_links
  │
  ├── dw_datasets
  └── dw_olap_cubes
```

---

## 9. Backend Design

### 9.1 Django Apps

| App | Purpose |
|-----|---------|
| `apps.ai_engine` | Core AI engine (internal + external) |
| `apps.ai_providers` | Provider management |
| `apps.ai_analytics` | Internal analytics service |
| `apps.ai_predictions` | Predictive modeling |
| `apps.ai_rca` | Root cause analysis |
| `apps.ai_copilot` | Copilot chat service |
| `apps.export_center` | Universal export engine |
| `apps.report_engine` | Report generation |
| `apps.share_center` | Link sharing |
| `apps.data_warehouse` | DW management |

### 9.2 Service Layer

```python
# ai_engine/services/analytics_service.py
class AnalyticsService:
    """Internal analytics engine - pure Python, no AI"""

    def summary(self, data: pd.DataFrame, columns: list[str]) -> dict:
        """Summary statistics"""
        pass

    def stats(self, data: pd.DataFrame) -> dict:
        """Statistical analysis"""
        pass

    def trend(self, data: pd.DataFrame, x: str, y: str) -> dict:
        """Trend analysis with linear regression"""
        pass

    def correlation(self, data: pd.DataFrame) -> dict:
        """Correlation matrix"""
        pass

    def forecast(self, data: pd.DataFrame, periods: int) -> dict:
        """Simple forecast (moving average, holt-winters)"""
        pass

    def outlier_detection(self, data: pd.DataFrame, column: str) -> dict:
        """IQR-based outlier detection"""
        pass

    def seasonal_decompose(self, data: pd.DataFrame, period: int) -> dict:
        """Seasonal decomposition"""
        pass

    def pivot(self, data: pd.DataFrame, rows, cols, values, agg) -> dict:
        """Pivot table generation"""
        pass


# ai_engine/services/ai_service.py
class AIService:
    """AI-powered analysis engine"""

    def __init__(self):
        self.provider_manager = AIProviderManager()

    def analyze_nl(self, query: str, context: dict) -> AnalysisResult:
        """Natural language analysis"""
        pass

    def generate_insight(self, data: dict, context: dict) -> str:
        """Generate human-readable insight"""
        pass

    def recommend_action(self, analysis: dict) -> list[dict]:
        """Generate recommendations"""
        pass

    def explain_result(self, result: dict, audience: str) -> str:
        """Explain analysis in natural language"""
        pass


# ai_engine/services/provider_manager.py
class AIProviderManager:
    """Dynamic AI provider management"""

    def get_provider(self, task_type: str = None) -> AIProvider:
        """Get best available provider based on priority/fallback"""
        pass

    def execute(self, prompt: str, model: str = None) -> ProviderResponse:
        """Execute with automatic failover"""
        pass

    def health_check_all(self):
        """Check all provider health"""
        pass

    def get_usage_stats(self) -> dict:
        """Get usage statistics"""
        pass
```

### 9.3 Celery Tasks

```python
# Background tasks for heavy operations

@shared_task(bind=True, max_retries=3)
def run_ai_analysis(self, analysis_id: UUID):
    """Run AI analysis in background"""
    pass

@shared_task(bind=True)
def generate_report(self, report_id: UUID):
    """Generate report in background"""
    pass

@shared_task
def export_large_dataset(self, export_id: UUID):
    """Stream large dataset export"""
    pass

@shared_task
def train_prediction_model(self, model_id: UUID):
    """Train ML model in background"""
    pass

@shared_task
def refresh_materialized_views():
    """Periodic DW refresh"""
    pass

@shared_task
def health_check_providers():
    """Periodic provider health checks"""
    pass

@shared_task
def deliver_scheduled_report(schedule_id: UUID):
    """Deliver scheduled report"""
    pass
```

### 9.4 WebSocket Events

```python
# Real-time AI updates via WebSocket

Events:
- ai.progress       → Analysis progress updates
- ai.result         → Analysis complete
- ai.chat.response  → Streaming chat response
- export.progress   → Export progress
- export.complete   → Export ready for download
- prediction.update → New prediction available
- provider.status   → Provider health change
```

---

## 10. Frontend Design

### 10.1 Component Architecture

```
components/
├── ai/
│   ├── ai-copilot/
│   │   ├── copilot-fab.tsx          # Floating action button
│   │   ├── copilot-panel.tsx        # Slide-in chat panel
│   │   ├── copilot-message.tsx      # Chat bubble
│   │   ├── copilot-input.tsx        # Enhanced input
│   │   ├── copilot-suggestions.tsx  # Quick action buttons
│   │   └── copilot-typing.tsx       # Typing indicator
│   ├── ai-button.tsx                # Sparkle button wrapper
│   ├── ai-insight-card.tsx          # AI insight card
│   ├── ai-chart.tsx                 # AI-suggested chart
│   ├── ai-summary.tsx               # AI text summary
│   ├── ai-tooltip.tsx               # AI explanation tooltip
│   ├── ai-compare.tsx               # Side-by-side AI compare
│   └── ai-loading.tsx               # Pulsing loading bar
│
├── analytics/
│   ├── analytics-builder.tsx        # Query builder UI
│   ├── analysis-type-selector.tsx   # Operation picker
│   ├── data-source-picker.tsx       # Dataset selector
│   ├── filter-builder.tsx           # Filter conditions
│   ├── result-chart.tsx             # Dynamic chart renderer
│   ├── result-table.tsx             # Results table
│   └── result-summary.tsx           # Stats summary
│
├── export/
│   ├── export-dialog.tsx            # Export modal
│   ├── export-format-picker.tsx     # Format selection
│   ├── export-options.tsx           # Export configuration
│   ├── export-progress.tsx          # Progress bar
│   └── export-history.tsx           # Recent exports
│
├── report/
│   ├── report-viewer.tsx            # Report display
│   ├── report-scheduler.tsx         # Schedule configuration
│   ├── report-template-list.tsx     # Template selector
│   └── report-delivery.tsx          # Delivery config
│
├── share/
│   ├── share-dialog.tsx             # Share modal
│   ├── share-link.tsx               # Generated link display
│   └── share-permissions.tsx        # Permission picker
│
├── search/
│   ├── global-search.tsx            # Search bar (Cmd+K)
│   ├── search-results.tsx           # Results list
│   └── search-highlight.tsx         # Highlight wrapper
│
└── provider/
    ├── provider-list.tsx
    ├── provider-form.tsx
    ├── provider-card.tsx
    ├── provider-test.tsx            # Test connection
    └── provider-usage-chart.tsx
```

### 10.2 State Management

```typescript
// Zustand stores

interface AICopilotStore {
  isOpen: boolean;
  sessionId: string | null;
  messages: Message[];
  isThinking: boolean;
  context: CopilotContext;
  open: () => void;
  close: () => void;
  sendMessage: (text: string) => Promise<void>;
  setContext: (context: Partial<CopilotContext>) => void;
  clearSession: () => void;
}

interface AnalyticsStore {
  dataSource: string | null;
  analysisType: string | null;
  filters: Filter[];
  result: AnalysisResult | null;
  isRunning: boolean;
  setDataSource: (source: string) => void;
  setAnalysisType: (type: string) => void;
  runAnalysis: () => Promise<void>;
  clearResult: () => void;
}

interface ExportStore {
  isOpen: boolean;
  source: ExportSource | null;
  format: string;
  options: ExportOptions;
  progress: number;
  isExporting: boolean;
  startExport: () => Promise<void>;
  cancelExport: () => void;
}
```

### 10.3 AI Button Integration

Every data display component gets an optional AI button:

```tsx
// Usage on any page
<MetricsCard
  title="OEE"
  value="85.2%"
  trend="+2.1%"
  onAIExplain={() => copilot.open({ context: { entity: 'kpi', id: 'oee' } })}
/>

// AIButton wrapper
<AIButton
  context={{ type: 'chart', data: chartData }}
  actions={['explain', 'forecast', 'compare']}
/>

// Automatic via higher-order component
withAI(AlarmList)  // Adds AI button to each alarm row
```

---

## 11. Export Center

### 11.1 Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Export Center                            │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────┐  │
│  │            Format Handlers                           │  │
│  │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────────┐  │  │
│  │  │PDF   │ │Excel │ │CSV   │ │Word  │ │PowerPoint│  │  │
│  │  └──────┘ └──────┘ └──────┘ └──────┘ └──────────┘  │  │
│  │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────────┐  │  │
│  │  │HTML  │ │JSON  │ │SQL   │ │PNG   │ │SVG       │  │  │
│  │  └──────┘ └──────┘ └──────┘ └──────┘ └──────────┘  │  │
│  │  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────────┐  │  │
│  │  │MD    │ │XML   │ │YAML  │ │ZIP   │ │Print     │  │  │
│  │  └──────┘ └──────┘ └──────┘ └──────┘ └──────────┘  │  │
│  └──────────────────────────────────────────────────────┘  │
│                       │                                     │
│  ┌────────────────────▼────────────────────────────────┐  │
│  │           Export Pipeline                           │  │
│  │  Collect → Transform → Format → Compress → Deliver │  │
│  └─────────────────────────────────────────────────────┘  │
│                       │                                     │
│  ┌────────────────────▼────────────────────────────────┐  │
│  │           Delivery Channels                        │  │
│  │  Download │ Email │ FTP │ S3 │ Webhook │ Share     │  │
│  └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 11.2 Export API

```python
# ExportService
class ExportService:
    def export(self, request: ExportRequest) -> ExportResult:
        """
        request = {
            source_type: "dashboard" | "chart" | "table" | "report" | "dataset",
            source_id: UUID,
            format: "pdf" | "xlsx" | "csv" | "docx" | ...,
            options: {
                orientation, page_size, include_charts, include_ai,
                filters, columns, template_id
            }
        }
        """
        # 1. Collect data from source
        # 2. Transform to intermediate format
        # 3. Format to target format
        # 4. Compress if needed
        # 5. Store / return download URL
        pass

    def export_stream(self, request: ExportRequest):
        """Stream large exports chunk by chunk"""
        pass

    def schedule_export(self, request: ExportRequest, schedule: ScheduleConfig):
        """Schedule recurring export"""
        pass
```

### 11.3 Supported Formats Detail

| Format | Library | Notes |
|--------|---------|-------|
| PDF | Chrome Print / WeasyPrint | Print-ready, A3/A4/A5, landscape/portrait |
| Excel | openpyxl | Multi-sheet, formulas, charts, formatting |
| CSV | csv | UTF-8 BOM for Excel compatibility |
| Word | python-docx | Sections, headers, tables, charts |
| PowerPoint | svg_to_pptx | One slide per chart/page |
| HTML | Jinja2 template | Self-contained or with assets |
| Markdown | - | GitHub-flavored |
| JSON | - | Pretty-printed |
| XML | - | With XSD schema |
| YAML | - | Clean format |
| SQL | - | INSERT statements |
| PNG | Chromium screenshot | Full page or element |
| SVG | - | Vector charts |
| Print | Browser print API | Print dialog |

---

## 12. Report Engine

### 12.1 Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Report Engine                           │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────┐  │
│  │            Template System                           │  │
│  │  ┌────────────────────────────────────────────────┐  │  │
│  │  │  Jinja2 Templates (HTML → PDF via Chrome)      │  │  │
│  │  │  Sections: header, footer, toc, content        │  │  │
│  │  │  Variables: {{ factory_name }}, {{ date }}     │  │  │
│  │  │  Components: chart_block, table_block, ai_box  │  │  │
│  │  └────────────────────────────────────────────────┘  │  │
│  └──────────────────────────────────────────────────────┘  │
│                       │                                     │
│  ┌────────────────────▼────────────────────────────────┐  │
│  │            Data Collector                           │  │
│  │  - Fetch KPI values                                 │  │
│  │  - Run queries                                      │  │
│  │  - Generate charts                                  │  │
│  │  - Compile summaries                                │  │
│  └─────────────────────────────────────────────────────┘  │
│                       │                                     │
│  ┌────────────────────▼────────────────────────────────┐  │
│  │            Rendering Pipeline                       │  │
│  │  HTML Template → Chromium Print → PDF               │  │
│  │  → Add metadata (TOC, bookmarks, page numbers)      │  │
│  └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### 12.2 Report Templates

| Template | Sections |
|----------|----------|
| **Executive** | Dashboard summary, KPIs, key findings, recommendations, appendix |
| **Management** | Overview, production, quality, maintenance, energy, HR, financial |
| **Production** | OEE, output, downtime, scrap rate, cycle time, shift comparison |
| **OEE** | Availability, Performance, Quality, Loss tree, trend, by line/machine |
| **Maintenance** | MTBF, MTTR, work orders, parts used, cost, schedule compliance |
| **Energy** | Consumption, cost, peak, by source, by line, carbon footprint |
| **Quality** | Defect rate, yield, Pareto, by product, by shift, trend |
| **Alarm** | Count by severity, response time, top sources, trend |
| **Incident** | Open/closed, by type, by severity, SLA compliance |
| **Shift** | Output, downtime, quality, events, handover notes |
| **Operator** | Individual performance, attendance, quality, efficiency |
| **Custom** | User-defined sections and metrics |

### 12.3 Report Generation Flow

```
1. User selects Template + Filters + Schedule
2. Report Engine creates ReportSchedule
3. At scheduled time (or manually):
   a. DataCollector gathers all required data
   b. ChartGenerator creates chart images
   c. TemplateEngine renders HTML with data
   d. PDFRenderer generates PDF
   e. DeliveryService sends via configured channels
4. Report saved to storage + log entry created
```

---

## 13. Analytics Engine

### 13.1 Operations Catalog

| # | Operation | Type | Description |
|---|-----------|------|-------------|
| 1 | Summary | Internal | Count, sum, avg, min, max, median |
| 2 | Statistics | Internal | Std dev, variance, percentile, distribution |
| 3 | Aggregation | Internal | Group by, rollup, cube |
| 4 | Grouping | Internal | Multi-level grouping |
| 5 | Sorting | Internal | Asc/desc by any column |
| 6 | Filtering | Internal | Multiple conditions, AND/OR |
| 7 | Correlation | Internal | Pearson/Spearman correlation matrix |
| 8 | Comparison | Internal | Side-by-side period/group comparison |
| 9 | Ranking | Internal | Top N, bottom N, rank by metric |
| 10 | Trend | Internal | Linear trend, slope, R² |
| 11 | Forecast | Auto/Internal | Simple (MA, HW) or AI-enhanced |
| 12 | Variance | Internal | Actual vs target/budget analysis |
| 13 | Distribution | Internal | Histogram, frequency, density |
| 14 | Outlier | Internal | IQR, Z-score, isolation forest |
| 15 | Anomaly | AI/Internal | Time-series anomaly detection |
| 16 | Moving Average | Internal | SMA, EMA, WMA |
| 17 | Percent | Internal | Percentage of total, growth % |
| 18 | Ratio | Internal | Ratio between measures |
| 19 | Top | Internal | Top performers |
| 20 | Bottom | Internal | Bottom performers |
| 21 | Growth | Internal | Growth rate, CAGR |
| 22 | Decline | Internal | Decline rate analysis |
| 23 | Seasonality | Auto/Internal | Seasonal pattern detection |
| 24 | Pivot | Internal | Pivot table with drag-drop |
| 25 | KPI Analysis | Internal | KPI vs target, trend, alerts |
| 26 | Benchmark | Internal | Industry benchmark comparison |
| 27 | Drill Down | Internal | Navigate hierarchy |
| 28 | Drill Through | Internal | Navigate to detail |
| 29 | Cross Analysis | Internal | Multi-dimension analysis |
| 30 | NLP Query | AI | Natural language query |
| 31 | Root Cause | AI | 5 Whys, fishbone, correlation |
| 32 | Prediction | AI/ML | Advanced ML prediction |

### 13.2 Analysis Result Format

```json
{
  "id": "uuid",
  "type": "trend",
  "status": "completed",
  "data": {
    "chart": {
      "type": "line",
      "data": [...],
      "options": {...}
    },
    "table": {
      "columns": [...],
      "rows": [...]
    },
    "summary": {
      "text": "راندمان خط ۲ در ۷ روز گذشته ۱۲٪ کاهش داشته است.",
      "key_findings": [
        "شیفت A افت ۱۵٪ داشته",
        "ماشین ۴ بیشترین توقف را داشته",
        "ضایعات ۸٪ افزایش یافته"
      ],
      "confidence": 0.95
    },
    "statistics": {
      "mean": 85.3,
      "std": 6.2,
      "min": 72,
      "max": 98,
      "trend_slope": -1.7,
      "r_squared": 0.89
    }
  },
  "execution_time_ms": 234,
  "data_source": "production_facts",
  "created_at": "2026-07-29T14:32:00Z"
}
```

---

## 14. Dashboard Engine

### 14.1 Smart Dashboard Generation

AI can generate complete dashboards from natural language:

```python
# Example: User says "ساخت داشبورد تولید برای خط ۲"
ai_engine.generate_dashboard("""
    {
        "intent": "create_dashboard",
        "entity": "line",
        "entity_id": "line_2",
        "metrics": ["output", "oee", "downtime", "quality"],
        "period": "last_7_days"
    }
""")
```

Generated dashboard:

```json
{
  "title": "داشبورد تولید - خط ۲",
  "layout": "grid",
  "theme": "auto",
  "widgets": [
    {"type": "metrics_card", "metric": "oee", "pos": {"x": 0, "y": 0, "w": 3, "h": 1}},
    {"type": "metrics_card", "metric": "output", "pos": {"x": 3, "y": 0, "w": 3, "h": 1}},
    {"type": "metrics_card", "metric": "downtime", "pos": {"x": 6, "y": 0, "w": 3, "h": 1}},
    {"type": "metrics_card", "metric": "quality", "pos": {"x": 9, "y": 0, "w": 3, "h": 1}},
    {"type": "line_chart", "metric": "output_trend", "pos": {"x": 0, "y": 1, "w": 6, "h": 3}},
    {"type": "bar_chart", "metric": "downtime_by_reason", "pos": {"x": 6, "y": 1, "w": 6, "h": 3}},
    {"type": "gauge", "metric": "oee_gauge", "pos": {"x": 0, "y": 4, "w": 3, "h": 2}},
    {"type": "table", "metric": "shift_comparison", "pos": {"x": 3, "y": 4, "w": 9, "h": 2}}
  ]
}
```

### 14.2 AI-Enhanced Widget Types

| Widget | AI Enhancement |
|--------|----------------|
| MetricsCard | AI trend arrow + insight text |
| LineChart | AI-annotated events, forecast extension |
| BarChart | AI-sorted, AI color-coded |
| PieChart | AI-explained segments |
| Table | AI summary row |
| Gauge | AI variance explanation |
| Heatmap | AI-correlation insight |
| Map | AI-located anomalies |

---

## 15. API Design

### 15.1 REST Endpoints

```python
# ─── AI Engine API ───────────────────────────────────────

# Analytics
POST /api/ai/analytics/run/              # Run analysis (internal or AI)
GET  /api/ai/analytics/{id}/             # Get analysis result
GET  /api/ai/analytics/history/          # Analysis history
POST /api/ai/analytics/compare/          # Compare two analyses

# AI Copilot
POST /api/ai/copilot/chat/               # Send message (streaming)
GET  /api/ai/copilot/sessions/           # List chat sessions
POST /api/ai/copilot/sessions/           # Create new session
GET  /api/ai/copilot/sessions/{id}/      # Get session
PUT  /api/ai/copilot/sessions/{id}/      # Update session
DELETE /api/ai/copilot/sessions/{id}/    # Delete session
GET  /api/ai/copilot/sessions/{id}/messages/  # Get messages
POST /api/ai/copilot/sessions/{id}/title/     # Auto-generate title
POST /api/ai/copilot/explain/                 # Explain data/AI
POST /api/ai/copilot/action/{action}/         # Execute AI action

# AI Everywhere (context-aware)
POST /api/ai/context/explain/            # Explain current context
POST /api/ai/context/summarize/          # Summarize current data
POST /api/ai/context/analyze/            # Analyze current context
POST /api/ai/context/recommend/          # Recommend action

# Predictions
GET  /api/ai/predictions/models/         # List models
POST /api/ai/predictions/models/         # Create model
GET  /api/ai/predictions/models/{id}/    # Get model
PUT  /api/ai/predictions/models/{id}/    # Update
POST /api/ai/predictions/models/{id}/train/     # Train
POST /api/ai/predictions/models/{id}/predict/   # Run prediction
GET  /api/ai/predictions/results/        # List predictions

# Root Cause Analysis
POST /api/ai/rca/                        # Run RCA
GET  /api/ai/rca/{id}/                   # Get RCA result
GET  /api/ai/rca/                        # List RCAs

# Providers
GET  /api/ai/providers/                  # List providers
POST /api/ai/providers/                  # Add provider
GET  /api/ai/providers/{id}/             # Get provider
PUT  /api/ai/providers/{id}/             # Update provider
DELETE /api/ai/providers/{id}/           # Delete provider
POST /api/ai/providers/test/             # Test connection
POST /api/ai/providers/health-check/     # Health check all

# ─── Export API ──────────────────────────────────────────

POST /api/export/                        # Create export
GET  /api/export/{id}/                   # Get export status
GET  /api/export/{id}/download/          # Download file
GET  /api/export/history/                # Export history
DELETE /api/export/{id}/                 # Delete export
POST /api/export/schedule/               # Schedule export
GET  /api/export/formats/                # Available formats
GET  /api/export/templates/              # Export templates
POST /api/export/templates/              # Save template

# ─── Reports API ─────────────────────────────────────────

GET  /api/reports/templates/             # Report templates
POST /api/reports/generate/              # Generate report
GET  /api/reports/{id}/                  # Get report
GET  /api/reports/{id}/download/         # Download report
GET  /api/reports/schedules/             # Report schedules
POST /api/reports/schedules/             # Create schedule
PUT  /api/reports/schedules/{id}/        # Update schedule
DELETE /api/reports/schedules/{id}/      # Delete schedule

# ─── Share API ───────────────────────────────────────────

POST /api/share/                         # Create share link
GET  /api/share/{token}/                 # Access shared item
DELETE /api/share/{id}/                  # Revoke share
GET  /api/share/                         # My shared links

# ─── Search API ──────────────────────────────────────────

GET  /api/search/?q=...                  # Global search

# ─── Data Warehouse API ──────────────────────────────────

GET  /api/dw/datasets/                   # List datasets
GET  /api/dw/datasets/{id}/             # Get dataset
POST /api/dw/datasets/{id}/query/       # Query dataset
POST /api/dw/datasets/{id}/refresh/     # Refresh dataset
GET  /api/dw/cubes/                     # List OLAP cubes
POST /api/dw/cubes/{id}/query/          # Query cube
```

### 15.2 WebSocket

```python
# WS endpoint: ws://host/ws/ai/{session_id}/
# For streaming AI responses

# Client → Server
{
  "type": "chat_message",
  "content": "چرا راندمان خط ۲ کم شده؟",
  "context": { "page": "production/lines/2" }
}

# Server → Client (streaming)
{"type": "token", "content": "تحلیل"}
{"type": "token", "content": "کردم"}
{"type": "token", "content": "..."}
{"type": "chart", "data": {...}}
{"type": "complete", "summary": "..."}

# Server → Client (progress)
{"type": "progress", "stage": "fetching_data", "percent": 30}
{"type": "progress", "stage": "analyzing", "percent": 60}
{"type": "progress", "stage": "generating_response", "percent": 90}
```

---

## 16. Security

### 16.1 Data Privacy

| Concern | Solution |
|---------|----------|
| API Keys | AES-256 encrypted at rest, decrypted only in memory |
| Factory Data | Tenant isolation on all AI queries |
| Chat History | User-scoped, never shared between tenants |
| Export Files | Time-limited signed URLs |
| Share Links | Optional password + expiry |
| AI Training | No customer data used for model training |

### 16.2 Provider Security

- API keys encrypted with Django's `FERNET_KEYS` or AWS KMS
- Local models (Ollama) never send data outside factory network
- Azure OpenAI with managed identity (no API key exposed)
- All AI requests logged with full audit trail

### 16.3 Permission System

```python
# New permissions for Phase 5
AI_VIEW_ANALYTICS     = "ai.view_analytics"
AI_RUN_ANALYSIS       = "ai.run_analysis"
AI_USE_COPILOT        = "ai.use_copilot"
AI_MANAGE_PROVIDERS   = "ai.manage_providers"
AI_VIEW_PREDICTIONS   = "ai.view_predictions"
AI_RUN_PREDICTIONS    = "ai.run_predictions"
AI_VIEW_RCA           = "ai.view_rca"
AI_RUN_RCA            = "ai.run_rca"
EXPORT_ANY            = "export.any"
EXPORT_PDF            = "export.pdf"
EXPORT_EXCEL          = "export.excel"
EXPORT_SQL            = "export.sql"
REPORT_CREATE         = "report.create"
REPORT_SCHEDULE       = "report.schedule"
SHARE_CREATE          = "share.create"
AI_VIEW_COST          = "ai.view_cost"  # View AI usage costs
```

### 16.4 Rate Limiting & Quotas

- Per-user AI request limits (configurable by tier)
- Per-provider rate limits
- Daily/monthly AI usage caps
- Export size limits (with streaming for large datasets)
- Export frequency limits

---

## 17. Performance

### 17.1 Strategy

| Concern | Approach |
|---------|----------|
| Slow AI responses | Streaming via WebSocket, show partial results |
| Large dataset export | Streaming, chunked, progress feedback |
| Heavy analysis | Background Celery tasks |
| Dashboard load | Cached widget data, Redis TTL |
| OLAP queries | Pre-aggregated materialized views |
| Chart rendering | Client-side with ECharts/D3, lazy load |
| AI provider failover | Circuit breaker, automatic fallback |
| Concurrent users | Rate limiting, queue-based execution |
| Storage | Compressed exports, auto-cleanup old exports |

### 17.2 Caching Strategy

```
┌──────────────┐
│  Redis Cache │
├──────────────┤
│ TTL 5s:      │ Real-time dashboard data
│ TTL 60s:     │ KPI values
│ TTL 300s:    │ Analytics results (same params)
│ TTL 3600s:   │ Dataset metadata, provider list
│ TTL 86400s:  │ Report templates, static config
└──────────────┘
```

### 17.3 Streaming Export

```python
class StreamingExportView(APIView):
    def get(self, request, export_id):
        export = ExportJob.objects.get(id=export_id)
        response = StreamingHttpResponse(
            streaming_content_generator(export),
            content_type='text/csv',
        )
        response['Content-Disposition'] = f'attachment; filename="{export.filename}"'
        return response
```

---

## 18. Development Standards

### 18.1 Python / Django

```python
# Service layer pattern
class AnalyticsService:
    """Single responsibility, injectable, testable"""

    def __init__(self, cache_service=None, audit_service=None):
        self.cache = cache_service or CacheService()
        self.audit = audit_service or AuditService()

    def run_analysis(self, params) -> AnalysisResult:
        # 1. Validate
        # 2. Check cache
        # 3. Execute
        # 4. Cache result
        # 5. Audit log
        # 6. Return
        pass
```

### 18.2 TypeScript / Next.js

```typescript
// Component pattern
interface AIButtonProps {
  context: AIContext;
  actions: AIAction[];
  onResult?: (result: AIResult) => void;
  variant?: 'icon' | 'text' | 'full';
}

// Custom hook pattern
function useAIAnalysis(context: AIContext) {
  return useQuery({
    queryKey: ['ai-analysis', context],
    queryFn: () => api.post('/ai/context/analyze/', context),
    enabled: false, // manual trigger
  });
}
```

### 18.3 Testing

| Layer | Testing Strategy |
|-------|-----------------|
| Internal Analytics | Unit tests with known datasets, compare against numpy/scipy |
| AI Service | Mock providers, test prompt generation & response parsing |
| Provider Manager | Integration tests with mock HTTP |
| Export | Golden file tests for each format |
| Frontend | Component tests with MSW for API mocking |
| E2E | Playwright for critical flows (analytics, export) |

### 18.4 Code Organization

```
apps/ai_engine/
├── services/
│   ├── analytics_service.py     # Internal analytics
│   ├── ai_service.py            # AI-powered analytics
│   ├── provider_manager.py      # Provider management
│   ├── copilot_service.py       # Copilot orchestration
│   ├── prediction_service.py    # ML predictions
│   └── rca_service.py           # Root cause analysis
├── models.py                    # Django models
├── serializers.py               # DRF serializers
├── views.py                     # API views
├── urls.py                      # URL routing
├── admin.py                     # Admin interface
├── tasks.py                     # Celery tasks
├── consumers.py                 # WebSocket consumers
├── utils/
│   ├── nlp_parser.py            # NL intent/entity parser
│   ├── chart_suggester.py       # Auto-chart selection
│   └── prompt_builder.py        # Dynamic prompt construction
└── tests/
    ├── test_analytics_service.py
    ├── test_provider_manager.py
    ├── test_copilot_service.py
    └── fixtures/
```

---

## 19. Roadmap

### Phase 5 Implementation Plan

```
Phase 5.1 — Foundation (Week 1-2)
├── AI Provider Manager (models, CRUD, health check)
├── Data Warehouse (migrations, materialized views)
├── Analytics Engine (internal operations)
└── API endpoints (analytics, providers)

Phase 5.2 — AI Integration (Week 3-4)
├── AI Service (NL parser, prompt builder)
├── Provider routing + failover
├── AI Copilot (basic chat)
├── WebSocket streaming
└── AI Everywhere buttons

Phase 5.3 — Analytics & Predictions (Week 5-6)
├── Analytics Center (full page)
├── Predictive models (training + inference)
├── Root Cause Analysis engine
└── Frontend dashboard

Phase 5.4 — Export & Reports (Week 7-8)
├── Export Center (all formats)
├── Report Engine (templates, generation)
├── Report Scheduling
├── Share Center
└── Print support

Phase 5.5 — Advanced Features (Week 9-10)
├── Smart Dashboard generation
├── Smart Report generation
├── Global Search
├── AI Chat History
├── Explainable AI
└── Performance optimization

Phase 5.6 — Polish & Deploy (Week 11-12)
├── UI/UX refinement
├── Micro-interactions
├── Permission system
├── Testing (unit, integration, E2E)
├── Documentation
├── Load testing
└── Production deployment
```

---

## Appendix A: Architecture Decision Records

### ADR-001: Dual Engine Design

**Decision:** Use two separate engines (Internal + AI) instead of a single AI-powered engine.  
**Rationale:** Simple statistical operations (sum, avg, trend) execute in milliseconds without AI overhead. AI calls cost money and add latency. Internal engine handles 50%+ of use cases.  
**Trade-off:** More code to maintain, but significantly better performance and cost for simple operations.

### ADR-002: Plugin Provider Architecture

**Decision:** Use abstract provider adapter pattern with plugin registration.  
**Rationale:** New providers can be added without modifying core code. Each provider implements a standard interface.  
**Trade-off:** Slightly more initial setup, but dramatically easier to extend.

### ADR-003: Materialized Views for DW

**Decision:** Pre-compute aggregates via PostgreSQL materialized views instead of real-time OLAP.  
**Rationale:** Factory analytics queries are predictable (hourly/daily/shift aggregation). Pre-computation gives sub-second response times.  
**Trade-off:** 15-60 minute data latency, but acceptable for strategic analytics.

### ADR-004: WebSocket for AI Streaming

**Decision:** Use WebSocket for AI copilot responses, REST for everything else.  
**Rationale:** AI responses take 2-10 seconds. Streaming tokens via WebSocket provides instant feedback. REST is simpler for CRUD operations.  
**Trade-off:** Additional infrastructure for WebSocket management.

---

> **Next: Implementation — Phase 5.1 starts with `gen_phase5.py`**
