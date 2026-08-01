# FactoryOS Phase 2 — Industrial Data Platform

## Architecture Document — Enterprise Multi-Tenant Industrial Data Platform

---

# 1. System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Load Balancer (Nginx)                        │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
              ┌────────────┴────────────┐
              │      API Gateway        │
              │   (DRF + Spectacular)   │
              └────────────┬────────────┘
                           │
          ┌────────────────┼───────────────────┐
          │                │                    │
    ┌─────┴─────┐   ┌─────┴─────┐       ┌──────┴──────┐
    │  Auth &   │   │   Core    │       │   Service   │
    │ Security  │   │ Services  │       │   Mesh      │
    └───────────┘   └───────────┘       └─────────────┘
          │                │                    │
┌─────────┼────────────────┼────────────────────┼─────────────────────┐
│         │                │                    │                     │
│  ┌──────┴──────┐  ┌─────┴──────┐     ┌──────┴──────┐               │
│  │  PLC/IIoT   │  │   Data     │     │   Business  │   NEW MODULES  │
│  │  Connector  │  │  Pipeline  │     │   Services  │               │
│  └──────┬──────┘  └─────┬──────┘     └──────┬──────┘               │
│         │               │                    │                     │
│  ┌──────┴──────┐  ┌─────┴──────┐     ┌──────┴──────┐              │
│  │   MQTT      │  │  Form      │     │  Dashboard  │              │
│  │   Engine    │  │  Builder   │     │  Builder    │              │
│  └──────┬──────┘  └─────┬──────┘     └──────┬──────┘              │
│         │               │                    │                     │
│  ┌──────┴──────┐  ┌─────┴──────┐     ┌──────┴──────┐              │
│  │   Tag       │  │  Analysis  │     │  Reporting  │              │
│  │   Manager   │  │  Engine    │     │  Engine     │              │
│  └─────────────┘  └────────────┘     └─────────────┘              │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
                           │
              ┌────────────┴────────────┐
              │      Data Warehouse     │
              │  (PostgreSQL + Timescale │
              │   + DuckDB + Redis)     │
              └─────────────────────────┘
                           │
              ┌────────────┴────────────┐
              │    Message Queue        │
              │  (RabbitMQ / Redis)     │
              └─────────────────────────┘
                           │
              ┌────────────┴────────────┐
              │     MQTT Broker         │
              │   (EMQX / Mosquitto)    │
              └─────────────────────────┘
                           │
              ┌────────────┴────────────┐
              │   PLC Network / Field   │
              │   Devices & Sensors     │
              └─────────────────────────┘
```

## 1.1 Technology Stack

| Layer | Technology | Justification |
|-------|-----------|---------------|
| Backend Framework | Django 5.0 + DRF | Mature, enterprise-grade, existing Phase 1 investment |
| API Docs | drf-spectacular | OpenAPI 3.0, Swagger UI, Redoc |
| MQTT Broker | **EMQX** (Enterprise) | 5M+ concurrent connections, MQTT 5.0, cluster-ready, rule engine |
| MQTT Client | **paho-mqtt** + **asyncio-mqtt** | Async MQTT client for Django |
| PLC Protocols | **python-opcua** (OPC UA), **pyads** (Beckhoff), **snap7** (Siemens S7), **modbus-tk** (Modbus), **pylogix** (Allen-Bradley) | Support all major PLC brands |
| Timeseries DB | **TimescaleDB** (PostgreSQL extension) | PostgreSQL-native, continuous aggregates, compression, existing investment |
| Analytics DB | **DuckDB** (in-process OLAP) | Embedded analytics, zero-config, SQL, perfect for pivot/aggregation |
| Cache/Stream | **Redis Stack** | RedisJSON, RedisTimeSeries, RedisStreams for real-time data |
| Message Queue | **RabbitMQ** | Reliable delivery, routing, delayed queues |
| Data Pipeline | **Apache Kafka** (or Redis Streams for MVP) | Event sourcing, replay, partitioning |
| Chart Engine | **Apache ECharts** (frontend) + custom SVG renderer | 40+ chart types, 3D, real-time, streaming |
| Table Engine | **AG-Grid** Enterprise / TanStack Table | Virtual scrolling, pivot, infinite scroll, server-side |
| Dashboard | **react-grid-layout** / **react-dnd** | Drag & drop, responsive, grid system |
| Formula Engine | **math.js** + **expr-eval** | Safe expression parsing, custom functions |
| Form Builder | **react-jsonschema-form** / custom | Dynamic form generation from JSON schema |
| Frontend | Next.js 14 + Tailwind + shadcn/ui | Existing investment, RTL support |
| Real-time | **Django Channels** + WebSocket | Live updates, streaming charts |
| Monitoring | **Prometheus** + **Grafana** | Industry standard, or custom dashboard engine |
| Backup | **pg_dump** + **WAL-G** | Continuous archiving, point-in-time recovery |

---

# 2. Module Structure (Microservice Ready)

## 2.1 New Django Apps

```
factoryos_v2/
├── apps/
│   ├── plcs/                  # PLC Management (NEW)
│   │   ├── models.py          # PLC, Tag, TagGroup, TagHistory
│   │   ├── mqtt.py            # MQTT client & message handler
│   │   ├── connectors/        # Protocol adapters
│   │   │   ├── opcua.py
│   │   │   ├── s7.py          # Siemens S7
│   │   │   ├── modbus.py
│   │   │   ├── beckhoff.py
│   │   │   └── allen_bradley.py
│   │   ├── discovery.py       # Auto Tag Discovery
│   │   ├── scanner.py         # Auto Scan Engine
│   │   ├── mapper.py          # Auto Mapping
│   │   ├── validator.py       # Data Validation
│   │   ├── quality.py         # Quality Scoring
│   │   ├── anomaly.py         # Anomaly Detection
│   │   ├── pipeline.py        # Data Ingestion Pipeline
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── forms/                 # Form Builder (NEW)
│   │   ├── models.py          # Form, FormField, FormData, FormValidation
│   │   ├── builder.py         # Form Builder Engine
│   │   ├── renderer.py        # Dynamic Form Renderer
│   │   ├── validator.py       # Form Validation
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── warehouse/             # Data Warehouse (NEW)
│   │   ├── models.py          # Dataset, DataSource, VirtualTable
│   │   ├── query_builder.py   # Dynamic SQL Query Builder
│   │   ├── joins.py           # Join/Merge/Relationship Engine
│   │   ├── materialized.py    # Materialized View Manager
│   │   ├── snapshot.py        # Snapshot & Archive
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── analysis/              # Analysis Engine (NEW)
│   │   ├── models.py          # Analysis, PivotConfig, SavedView
│   │   ├── pivot.py           # Pivot Table Engine
│   │   ├── aggregation.py     # Aggregation Engine
│   │   ├── ranking.py         # Ranking & Sorting
│   │   ├── drill.py           # Drill Down/Through
│   │   ├── export.py          # Export (Excel, PDF, CSV)
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── charts/                # Chart Engine (NEW)
│   │   ├── models.py          # Chart, ChartConfig, ChartSeries
│   │   ├── engines/           # Rendering engines
│   │   │   ├── echarts.py     # ECharts config builder
│   │   │   └── static.py      # SVG/PNG export
│   │   ├── types.py           # All chart type definitions
│   │   ├── serializer.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── formulas/              # Formula Engine (NEW)
│   │   ├── models.py          # Formula, FormulaCategory
│   │   ├── parser.py          # Formula Parser (math.js compatible)
│   │   ├── executor.py        # Formula Execution Engine
│   │   ├── functions/         # Built-in function library
│   │   │   ├── arithmetic.py
│   │   │   ├── logical.py
│   │   │   ├── date.py
│   │   │   ├── string.py
│   │   │   ├── aggregation.py
│   │   │   ├── window.py
│   │   │   └── lookup.py
│   │   ├── serializer.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── dashboards/            # Dashboard Builder (NEW)
│   │   ├── models.py          # Dashboard, Widget, WidgetConfig
│   │   ├── layout.py          # Grid Layout Engine
│   │   ├── themes.py          # Dashboard Themes
│   │   ├── export.py          # Dashboard Export (PDF, Image)
│   │   ├── serializer.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   ├── monitoring/            # Enhanced Monitoring (UPDATE Phase 1)
│   │   ├── models.py          # Extended: LivePLCStatus, Heartbeat
│   │   ├── live.py            # Real-time monitoring service
│   │   ├── health.py          # Health check engine
│   │   ├── performance.py     # Performance metrics
│   │   ├── serializers.py
│   │   ├── views.py
│   │   └── urls.py
│   │
│   └── reports/               # Report Engine (NEW)
│       ├── models.py          # Report, ReportSchedule, ReportTemplate
│       ├── generator.py       # Report Generator (PDF, Excel, HTML)
│       ├── scheduler.py       # Report Scheduling
│       ├── serializer.py
│       ├── views.py
│       └── urls.py
```

---

# 3. Database Schema (ERD)

## 3.1 PLC & IIoT Module

```sql
-- ============================================
-- PLC Management
-- ============================================
CREATE TABLE plcs_plc (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants_tenant(id),
    name VARCHAR(255) NOT NULL,
    code VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    logo_url VARCHAR(500),
    color VARCHAR(7),             -- Hex color e.g. #FF0000
    location JSONB,                -- {lat, lng, floor, building}
    unit_id UUID REFERENCES organization_unit(id),
    production_line VARCHAR(255),
    factory_id UUID REFERENCES tenants_tenant(id),
    
    -- PLC Type Info
    brand VARCHAR(100),            -- Siemens, Allen-Bradley, Beckhoff, Mitsubishi, Omron, Modbus
    model VARCHAR(255),
    firmware VARCHAR(100),
    version VARCHAR(50),
    
    -- Connection
    ip_address INET,
    port INTEGER,
    protocol VARCHAR(50),          -- opcua, s7, modbus, beckhoff, allen_bradley
    mqtt_topic VARCHAR(500),
    broker_id UUID REFERENCES connections_connection(id),
    
    -- Status
    connection_status VARCHAR(20) DEFAULT 'disconnected', -- online, offline, error
    is_active BOOLEAN DEFAULT true,
    heartbeat_at TIMESTAMPTZ,
    last_seen_at TIMESTAMPTZ,
    
    -- Metadata
    tag_count INTEGER DEFAULT 0,
    quality_score DECIMAL(5,2),
    scan_interval INTEGER DEFAULT 1000, -- milliseconds
    auto_discovery BOOLEAN DEFAULT true,
    
    -- Audit
    created_by_id UUID REFERENCES accounts_user(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    
    CONSTRAINT valid_ip CHECK (ip_address IS NOT NULL OR broker_id IS NOT NULL)
);

-- ============================================
-- PLC Tags
-- ============================================
CREATE TABLE plcs_tag (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    plc_id UUID NOT NULL REFERENCES plcs_plc(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL REFERENCES tenants_tenant(id),
    
    -- Identity
    name VARCHAR(255) NOT NULL,
    display_name VARCHAR(255),
    description TEXT,
    category VARCHAR(100),          -- Temperature, Pressure, Speed, etc.
    group_name VARCHAR(100),        -- Logical grouping
    unit VARCHAR(50),               -- °C, bar, RPM, etc.
    
    -- Address
    address VARCHAR(500) NOT NULL,  -- Protocol-specific address
    data_type VARCHAR(30) NOT NULL, -- bool, int8, int16, int32, uint16, uint32, float, double, string, enum
    bit_position INTEGER,           -- For bit-level tags
    byte_offset INTEGER,
    word_offset INTEGER,
    array_size INTEGER DEFAULT 1,
    
    -- Scaling
    scaling_enabled BOOLEAN DEFAULT false,
    scale_factor DECIMAL(20,10) DEFAULT 1,
    scale_offset DECIMAL(20,10) DEFAULT 0,
    
    -- Limits
    alarm_high DECIMAL(20,5),
    alarm_low DECIMAL(20,5),
    warning_high DECIMAL(20,5),
    warning_low DECIMAL(20,5),
    critical_high DECIMAL(20,5),
    critical_low DECIMAL(20,5),
    deadband DECIMAL(20,5),
    
    -- Configuration
    enum_values JSONB,              -- {0: "Off", 1: "On", 2: "Error"}
    default_value VARCHAR(255),
    icon VARCHAR(50),
    color VARCHAR(7),
    formula VARCHAR(1000),          -- Derived tag formula
    access_level VARCHAR(20) DEFAULT 'read',  -- read, write, read_write
    
    -- Sampling
    sample_rate INTEGER DEFAULT 1000, -- milliseconds
    aggregation_type VARCHAR(20) DEFAULT 'last', -- avg, min, max, sum, count, last, first, delta
    interpolation VARCHAR(20) DEFAULT 'linear',  -- linear, step, spline
    
    -- Quality
    quality_score DECIMAL(5,2),
    is_alarm BOOLEAN DEFAULT false,
    is_virtual BOOLEAN DEFAULT false,  -- Calculated from other tags
    is_historical BOOLEAN DEFAULT true,
    
    -- Current Value (denormalized for fast access)
    current_value TEXT,
    current_quality VARCHAR(20) DEFAULT 'good', -- good, bad, uncertain, substituted
    last_change_at TIMESTAMPTZ,
    
    -- Order
    sort_order INTEGER DEFAULT 0,
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    
    UNIQUE(plc_id, name)
);

-- ============================================
-- Tag History (Time-Series)
-- ============================================
CREATE TABLE plcs_tag_history (
    time TIMESTAMPTZ NOT NULL,
    tag_id UUID NOT NULL REFERENCES plcs_tag(id) ON DELETE CASCADE,
    tenant_id UUID NOT NULL REFERENCES tenants_tenant(id),
    value TEXT,
    quality VARCHAR(20),
    source VARCHAR(50) DEFAULT 'plc',  -- plc, formula, manual, form
    
    PRIMARY KEY (tag_id, time)
);

-- Convert to hypertable (TimescaleDB)
-- SELECT create_hypertable('plcs_tag_history', 'time', chunk_time_interval => INTERVAL '1 day');

-- ============================================
-- Auto-Discovery Log
-- ============================================
CREATE TABLE plcs_discovery_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    plc_id UUID NOT NULL REFERENCES plcs_plc(id),
    tag_name VARCHAR(255),
    address VARCHAR(500),
    data_type VARCHAR(30),
    status VARCHAR(20),           -- discovered, mapped, skipped, error
    confidence DECIMAL(5,2),      -- Auto-mapping confidence
    raw_data JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- Tag Groups
-- ============================================
CREATE TABLE plcs_tag_group (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    plc_id UUID REFERENCES plcs_plc(id),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    color VARCHAR(7),
    icon VARCHAR(50),
    parent_id UUID REFERENCES plcs_tag_group(id),
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- Alarm Events
-- ============================================
CREATE TABLE plcs_alarm (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tag_id UUID NOT NULL REFERENCES plcs_tag(id),
    plc_id UUID NOT NULL REFERENCES plcs_plc(id),
    tenant_id UUID NOT NULL REFERENCES tenants_tenant(id),
    
    alarm_type VARCHAR(50) NOT NULL,  -- high, low, critical_high, critical_low, warning, digital
    priority VARCHAR(20) NOT NULL DEFAULT 'medium', -- critical, high, medium, low
    severity INTEGER DEFAULT 5,
    
    message TEXT,
    current_value DECIMAL(20,5),
    threshold_value DECIMAL(20,5),
    
    status VARCHAR(20) DEFAULT 'active',  -- active, acknowledged, resolved, shelved
    acknowledged_by_id UUID REFERENCES accounts_user(id),
    acknowledged_at TIMESTAMPTZ,
    resolved_by_id UUID REFERENCES accounts_user(id),
    resolved_at TIMESTAMPTZ,
    
    duration_seconds INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    resolved_at_timeline TIMESTAMPTZ
);
```

## 3.2 Form Builder

```sql
-- ============================================
-- Form Definitions
-- ============================================
CREATE TABLE forms_form (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants_tenant(id),
    name VARCHAR(255) NOT NULL,
    code VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    category VARCHAR(100),
    icon VARCHAR(50),
    color VARCHAR(7),
    version INTEGER DEFAULT 1,
    status VARCHAR(20) DEFAULT 'draft',  -- draft, published, archived
    layout JSONB,                        -- Grid layout configuration
    theme JSONB,                         -- Form theme overrides
    is_template BOOLEAN DEFAULT false,
    allow_offline BOOLEAN DEFAULT false,
    require_approval BOOLEAN DEFAULT false,
    approval_flow_id UUID,
    data_retention_days INTEGER DEFAULT 365,
    
    created_by_id UUID REFERENCES accounts_user(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- Form Fields
-- ============================================
CREATE TABLE forms_form_field (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    form_id UUID NOT NULL REFERENCES forms_form(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    label VARCHAR(255),
    field_type VARCHAR(50) NOT NULL,  -- text, number, date, select, multi_select, file, image, signature, barcode, qrcode, gps, table, calculated, etc.
    
    -- Validation
    required BOOLEAN DEFAULT false,
    unique_field BOOLEAN DEFAULT false,
    min_length INTEGER,
    max_length INTEGER,
    min_value DECIMAL(20,5),
    max_value DECIMAL(20,5),
    regex_pattern VARCHAR(500),
    custom_validation VARCHAR(1000),   -- Formula-based validation
    
    -- Options (for select/multi-select)
    options JSONB,         -- [{value: "opt1", label: "Option 1"}]
    options_dynamic JSONB, -- Dynamic options from dataset
    
    -- Layout
    sort_order INTEGER DEFAULT 0,
    column_span INTEGER DEFAULT 1,  -- Grid columns
    row_span INTEGER DEFAULT 1,
    section VARCHAR(255),           -- Form section/group
    
    -- Defaults
    default_value TEXT,
    placeholder VARCHAR(500),
    help_text TEXT,
    
    -- Logic
    visibility_rule VARCHAR(1000),  -- Formula-based show/hide
    readonly_rule VARCHAR(1000),    -- Formula-based readonly
    calculated_formula VARCHAR(1000), -- Auto-calculated field
    
    -- Data type for analysis pipeline
    data_type VARCHAR(30),           -- string, number, boolean, date, geolocation
    
    config JSONB DEFAULT '{}',       -- Field-specific config
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- Form Submissions (Data)
-- ============================================
CREATE TABLE forms_form_data (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    form_id UUID NOT NULL REFERENCES forms_form(id),
    tenant_id UUID NOT NULL REFERENCES tenants_tenant(id),
    data JSONB NOT NULL,              -- {field_name: value, ...}
    status VARCHAR(20) DEFAULT 'submitted',  -- draft, submitted, approved, rejected
    submitted_by_id UUID REFERENCES accounts_user(id),
    submitted_at TIMESTAMPTZ,
    geo_location JSONB,               -- {lat, lng}
    device_info JSONB,                 -- Browser, device, OS
    
    -- Approval
    approved_by_id UUID REFERENCES accounts_user(id),
    approved_at TIMESTAMPTZ,
    rejection_reason TEXT,
    
    -- Version
    version INTEGER DEFAULT 1,
    parent_id UUID REFERENCES forms_form_data(id),  -- For revisions
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- GIN index for JSONB querying
CREATE INDEX idx_forms_form_data_json ON forms_form_data USING GIN (data jsonb_path_ops);
```

## 3.3 Data Warehouse

```sql
-- ============================================
-- Data Sources
-- ============================================
CREATE TABLE warehouse_datasource (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants_tenant(id),
    name VARCHAR(255) NOT NULL,
    source_type VARCHAR(50) NOT NULL,  -- plc, form, csv, api, manual, calculated
    
    -- References
    plc_id UUID REFERENCES plcs_plc(id),
    form_id UUID REFERENCES forms_form(id),
    
    -- Connection
    config JSONB DEFAULT '{}',
    refresh_interval INTEGER,         -- seconds
    last_sync_at TIMESTAMPTZ,
    sync_status VARCHAR(20) DEFAULT 'idle',
    
    schema_definition JSONB,          -- Auto-detected schema
    row_count BIGINT DEFAULT 0,
    size_bytes BIGINT DEFAULT 0,
    
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- Datasets
-- ============================================
CREATE TABLE warehouse_dataset (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants_tenant(id),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    dataset_type VARCHAR(30) NOT NULL, -- table, virtual, calculated, materialized_view, snapshot
    
    -- Source
    source_id UUID REFERENCES warehouse_datasource(id),
    source_table VARCHAR(255),         -- Physical table name
    
    -- Definition
    definition JSONB,                  -- SQL or configuration
    columns JSONB,                     -- [{name, type, label, format}]
    relationships JSONB,               -- [{type: 'join', target_dataset, conditions}]
    
    -- Cache
    cache_enabled BOOLEAN DEFAULT true,
    cache_ttl INTEGER DEFAULT 300,     -- seconds
    cache_size BIGINT,
    
    is_published BOOLEAN DEFAULT false,
    tags JSONB,
    version INTEGER DEFAULT 1,
    
    created_by_id UUID REFERENCES accounts_user(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

<!-- Note: Full ERD continues for all 11 new modules. See appendix for complete SQL. -->
```

---

# 4. Data Flow Architecture

## 4.1 PLC Data Pipeline

```
PLC Device
    │
    ▼
┌──────────────────────────────────────────────────────────────┐
│ Connection Layer (Protocol Adapters)                         │
│ OPC UA │ S7 │ Modbus │ Beckhoff │ Allen-Bradley │ Profinet   │
└────────────────────────────────┬─────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────┐
│ Tag Discovery & Auto-Scan                                    │
│ • Read tags from PLC configuration                           │
│ • Auto-detect data types and addresses                        │
│ • Map to system tags (confidence scoring)                     │
│ • Create new tags or update existing                          │
└────────────────────────────────┬─────────────────────────────┘
                                │
                                ▼
┌──────────────────────────────────────────────────────────────┐
│ Data Ingestion Pipeline                                      │
│                                                              │
│ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│ │Validation│ │ Cleaning │ │Transform │ │ Normalize│       │
│ └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘       │
│      │            │            │            │              │
│ ┌────┴─────┐ ┌────┴─────┐ ┌───┴──────┐ ┌───┴──────┐       │
│ │ Quality  │ │ Anomaly  │ │Duplicate │ │  Health  │       │
│ │  Score   │ │Detection │ │  Check   │ │  Check   │       │
│ └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘       │
│      │            │            │            │              │
└──────┼────────────┼────────────┼────────────┼──────────────┘
       │            │            │            │
       ▼            ▼            ▼            ▼
┌──────────────────────────────────────────────────────────────┐
│                     Stream Processor                         │
│           (Redis Streams / Kafka / RabbitMQ)                 │
└────────────────────────────────┬─────────────────────────────┘
                                │
            ┌───────────────────┼───────────────────┐
            ▼                   ▼                   ▼
┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
│  TimescaleDB     │ │  Redis Cache     │ │  MQTT Re-publish │
│  (Raw + Aggreg.) │ │  (Live Values)   │ │  (Real-time      │
│                  │ │                  │ │   subscribers)   │
└──────────────────┘ └──────────────────┘ └──────────────────┘
            │                   │
            ▼                   ▼
┌────────────────────────────────────────────┐
│           Analysis Engine                  │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────────┐ │
│  │Pivot │ │Chart │ │Table │ │Dashboard │ │
│  └──────┘ └──────┘ └──────┘ └──────────┘ │
└────────────────────────────────────────────┘
```

## 4.2 Form Data Pipeline

```
User submits form via Form Builder
    │
    ▼
┌──────────────────────────────────────────┐
│ Form Submission Handler                   │
│ • Validate fields                         │
│ • Process file uploads                    │
│ • Execute calculated fields               │
│ • Geo-location capture                    │
└────────────────┬─────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────┐
│ Normalization Engine                      │
│ • Flatten nested JSON                    │
│ • Convert types to canonical format      │
│ • Map form fields to data warehouse cols │
└────────────────┬─────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────┐
│ Same Pipeline as PLC Data                │
│ (Validation → Quality → Storage)         │
└──────────────────────────────────────────┘
```

---

# 5. Data Analysis Engine

## 5.1 Architecture

```
User Request (API call with query parameters)
    │
    ▼
┌──────────────────────────────────────────┐
│ Query Interpreter                         │
│ • Parse query type (pivot, chart, table)  │
│ • Extract dimensions, measures, filters   │
│ • Resolve dataset references              │
└────────────────┬─────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────┐
│ SQL Generator                             │
│ • Generate optimal SQL from abstract query│
│ • Apply security filters (tenant RBAC)    │
│ • Use TimescaleDB time functions          │
│ • Apply DuckDB for complex aggregations   │
└────────────────┬─────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────┐
│ Execution Engine                          │
│ • Route to appropriate database           │
│ • Apply caching layer                     │
│ • Parallel query execution                │
│ • Result streaming for large datasets     │
└────────────────┬─────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────┐
│ Post-Processor                            │
│ • Apply pivot transformation             │
│ • Calculate derived fields               │
│ • Apply formatting                       │
│ • Paginate / slice results               │
└────────────────┬─────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────┐
│ Response Formatter                        │
│ • Return chart-compatible JSON            │
│ • Return table-compatible JSON            │
│ • Return export-ready format              │
└──────────────────────────────────────────┘
```

## 5.2 Supported Query Types

| Type | Description |
|------|-------------|
| **Pivot** | Multi-dimensional cross-tabulation with row/column headers |
| **Aggregation** | SUM, AVG, COUNT, MIN, MAX, MEDIAN, MODE, STD, VAR |
| **Time-series** | Downsampling, interpolation, gap filling, rolling windows |
| **Ranking** | Top-N, Bottom-N, percentile rank, dense rank |
| **Drill Down** | Hierarchical dimension exploration (Factory → Line → Machine → Tag) |
| **Drill Through** | Navigate from summary to raw data |
| **Forecasting** | Moving average, linear regression, seasonal decomposition |
| **Statistical** | Correlation, distribution, outlier detection |

---

# 6. Chart Engine

## 6.1 Architecture

```
┌──────────────────────────────────────────────────────────────┐
│ Chart Engine                                                  │
│                                                              │
│ ┌────────────────┐  ┌────────────────┐  ┌────────────────┐  │
│ │ Query Builder   │  │ Data Fetcher   │  │ Config Builder │  │
│ │ (Determine     │  │ (Execute query │  │ (Generate      │  │
│ │  data needed)  │  │  from source)  │  │  ECharts JSON) │  │
│ └───────┬────────┘  └───────┬────────┘  └───────┬────────┘  │
│         │                   │                   │           │
│         └───────────────────┼───────────────────┘           │
│                             │                               │
│                    ┌────────┴────────┐                     │
│                    │  Chart Config   │                     │
│                    │  (ECharts JSON) │                     │
│                    └────────┬────────┘                     │
│                             │                               │
│                    ┌────────┴────────┐                     │
│                    │  Frontend       │                     │
│                    │  Renderer       │                     │
│                    │  (React/ECharts)│                     │
│                    └─────────────────┘                     │
└──────────────────────────────────────────────────────────────┘
```

## 6.2 All Chart Types

### Standard Charts
Line, Spline, Area (Stacked), Column (Grouped, Stacked), Bar (Horizontal)

### Statistical Charts
Histogram, Box Plot, Pareto, Control Chart, Scatter, Bubble

### Circular Charts
Pie, Donut, Gauge, Radar, Polar

### Hierarchical Charts
Treemap, Sunburst, Network, Sankey

### Financial Charts
Candlestick, Waterfall, Funnel

### Time-Series Charts
Timeline, Calendar Heatmap, Gantt

### Advanced Charts
Heatmap, 3D Charts, Chord

### Real-Time Charts
Live Line, Streaming Bars, Realtime Gauge

## 6.3 Interactive Features

```
┌────────────────────────────────────────────┐
│ Interactive Capabilities                    │
│                                            │
│ • Zoom / Pan / Brush                       │
│ • Data Point Tooltip                       │
│ • Click to Drill Down                      │
│ • Click to Filter (cross-filter)           │
│ • Legend Toggle                            │
│ • Data View (show raw data table)          │
│ • Animations (enter, update, exit)         │
│ • Export: PNG, SVG, PDF, CSV, Excel        │
│ • Share / Embed (iframe)                   │
│ • Auto-refresh (configurable interval)     │
│ • Threshold Lines / Reference Lines        │
│ • Markers / Annotations                    │
└────────────────────────────────────────────┘
```

---

# 7. Formula Engine

## 7.1 Architecture

```
┌──────────────────────────────────────────────────────────────┐
│ Formula Engine                                               │
│                                                              │
│ ┌───────────────┐  ┌───────────────┐  ┌───────────────┐     │
│ │  Parser       │  │  Validator    │  │  Optimizer    │     │
│ │  (AST Builder)│  │  (Type Check) │  │  (Simplify)   │     │
│ └───────┬───────┘  └───────┬───────┘  └───────┬───────┘     │
│         │                  │                  │              │
│         └──────────────────┼──────────────────┘              │
│                            │                                 │
│                    ┌───────┴───────┐                         │
│                    │  Executor     │                         │
│                    │  (math.js)    │                         │
│                    └───────┬───────┘                         │
│                            │                                 │
│                    ┌───────┴───────┐                         │
│                    │  Result       │                         │
│                    │  → Column     │                         │
│                    │  → Table      │                         │
│                    │  → Chart      │                         │
│                    │  → KPI        │                         │
│                    │  → Alarm      │                         │
│                    └───────────────┘                         │
└──────────────────────────────────────────────────────────────┘
```

## 7.2 Formula Functions

### Arithmetic
`ADD()`, `SUB()`, `MUL()`, `DIV()`, `MOD()`, `POW()`, `SQRT()`, `ABS()`, `ROUND()`, `CEIL()`, `FLOOR()`, `TRUNC()`

### Logical
`IF()`, `AND()`, `OR()`, `NOT()`, `SWITCH()`, `CASE()`, `COALESCE()`, `IFNULL()`

### Comparison
`EQ()`, `NEQ()`, `GT()`, `GTE()`, `LT()`, `LTE()`, `BETWEEN()`, `IN()`

### Statistical
`SUM()`, `AVG()`, `COUNT()`, `MIN()`, `MAX()`, `MEDIAN()`, `MODE()`, `STD()`, `VAR()`, `PERCENTILE()`, `CORR()`

### Date/Time
`NOW()`, `DATE()`, `YEAR()`, `MONTH()`, `DAY()`, `HOUR()`, `MINUTE()`, `SECOND()`, `DATEDIFF()`, `DATEADD()`, `WEEKDAY()`

### String
`CONCAT()`, `LEFT()`, `RIGHT()`, `MID()`, `LEN()`, `UPPER()`, `LOWER()`, `TRIM()`, `REPLACE()`, `REGEX()`, `MATCHES()`

### Window
`ROW_NUMBER()`, `RANK()`, `DENSE_RANK()`, `LAG()`, `LEAD()`, `FIRST_VALUE()`, `LAST_VALUE()`, `RUNNING_TOTAL()`, `RUNNING_AVG()`

### Lookup
`LOOKUP()`, `VLOOKUP()`, `MATCH()`, `INDEX()`, `FILTER()`

### Aggregation
`SUM_IF()`, `COUNT_IF()`, `AVG_IF()`, `GROUP_CONCAT()`

### Alarms
`ALARM_IF()`, `ALARM_COUNT()`, `ALARM_DURATION()`

### Custom
User-defined formulas composable from built-in functions

## 7.3 Formula Examples

```
// Alarm if temperature exceeds threshold
ALARM_IF({tag: "temp_reactor"} > 150, "High Temperature Alert")

// Efficiency calculation
({tag: "output_count"} / {tag: "max_capacity"}) * 100

// Rolling average (last 5 readings)
RUNNING_AVG({tag: "pressure"}, 5)

// Conditional aggregation
SUM_IF({dataset: "production"}, {field: "status"} == "completed", {field: "quantity"})

// Multi-step KPI
IF({tag: "machine_status"} == 1,
   ({tag: "good_parts"} / ({tag: "good_parts"} + {tag: "bad_parts"})) * 100,
   0)
```

---

# 8. Dashboard Builder

## 8.1 Architecture

```
┌──────────────────────────────────────────────────────────────┐
│ Dashboard Builder                                            │
│                                                              │
│ ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
│ │  Grid System │  │  Widget      │  │  Theme       │        │
│ │  (react-grid │  │  Manager     │  │  Engine      │        │
│ │   -layout)   │  │              │  │  (Light/Dark)│        │
│ └──────┬───────┘  └──────┬───────┘  └──────┬───────┘        │
│        │                 │                  │                │
│        └─────────────────┼──────────────────┘                │
│                          │                                   │
│                 ┌────────┴────────┐                         │
│                 │  Layout Engine  │                         │
│                 │  (Drag & Drop,  │                         │
│                 │   Resize, Move) │                         │
│                 └────────┬────────┘                         │
│                          │                                   │
│                 ┌────────┴────────┐                         │
│                 │  Persistence    │                         │
│                 │  (Save, Version,│                         │
│                 │   Template)     │                         │
│                 └─────────────────┘                         │
└──────────────────────────────────────────────────────────────┘
```

## 8.2 Widget Types

| Widget | Purpose |
|--------|---------|
| **Chart** | Any chart type from Chart Engine |
| **Table** | Any table type from Analysis Engine |
| **KPI** | Single number with trend indicator |
| **Gauge** | Radial gauge with min/max/target |
| **Card** | Rich text card with Markdown |
| **Image** | Static or dynamic image |
| **Video** | RTSP/RTMP camera stream |
| **PDF** | Embedded PDF viewer |
| **Map** | Geographic data visualization |
| **Calendar** | Event calendar |
| **Clock** | Live clock (local or factory time) |
| **Timeline** | Event timeline |
| **Alarm List** | Live alarm feed |
| **Machine Status** | Machine state with color coding |
| **Live Value** | Single tag live value |
| **HTML** | Custom HTML/JS widget |
| **Markdown** | Rich text documentation |
| **Iframe** | Embedded external content |
| **Custom** | User-defined React component |

---

# 9. Filtering Engine

## 9.1 Filter Types

```
┌──────────────────────────────────────────────────────────────┐
│ Filter Engine                                                │
│                                                              │
│ Combinators: AND, OR, NOT, Nested                            │
│                                                              │
│ Filters by dimension:                                        │
│ • Factory, Line, Machine, PLC, Tag                           │
│ • User, Role, Team, Department                              │
│ • Form, Form Status, Submission Date                         │
│ • Alarm, Alarm Status, Priority, Severity                    │
│ • Dataset, View, Category                                    │
│                                                              │
│ Filters by operator:                                         │
│ • =, ≠, >, ≥, <, ≤, BETWEEN, IN, NOT IN                     │
│ • CONTAINS, STARTS_WITH, ENDS_WITH                           │
│ • IS_NULL, IS_NOT_NULL                                       │
│ • REGEX, GLOB                                                │
│ • IS_TRUE, IS_FALSE                                          │
│                                                              │
│ Time filters:                                                │
│ • Absolute: Date picker from/to                              │
│ • Relative: Last N minutes/hours/days/weeks/months          │
│ • Rolling: Last 24h, this week, this month, this year       │
│ • Recurring: Same period last week/month/year               │
│                                                              │
│ Special:                                                     │
│ • Top-N, Bottom-N                                            │
│ • Custom formula-based filter                                │
│ • Saved filters (reusable)                                   │
│ • Quick filters (one-click presets)                          │
└──────────────────────────────────────────────────────────────┘
```

---

# 10. Permission System (Extended for Phase 2)

## 10.1 Role Definitions

| Role | Scope | Description |
|------|-------|-------------|
| **Super Admin** | Global | Full system access, manage all factories, PLCs, users |
| **Factory Owner** | Factory | Full access to their factory, manage users/roles |
| **Factory Admin** | Factory | Operational admin, manage tags, forms, dashboards |
| **Manager** | Factory | View all data, create reports and dashboards |
| **Supervisor** | Line/Area | View assigned lines, acknowledge alarms |
| **Operator** | Machine | View assigned machine data, enter form data |
| **Maintenance** | Factory | View alarms, PM schedules, work orders |
| **Analyst** | Factory | Full data access, create analyses and charts |
| **Viewer** | Factory | Read-only access to assigned dashboards |
| **Guest** | Factory | Limited read-only, time-limited access |

## 10.2 Permission Matrix

```
┌─────────────────────┬──────────┬─────────┬─────────┬────────┬────────┐
│ Feature              │ Super    │ Factory │ Factory │ Manager│Operator│
│                     │ Admin    │ Owner   │ Admin   │        │        │
├─────────────────────┼──────────┼─────────┼─────────┼────────┼────────┤
│ Manage PLCs         │    ✓     │    ✓    │    ✓    │   -    │   -    │
│ Define Tags         │    ✓     │    ✓    │    ✓    │   -    │   -    │
│ View Tag Data       │    ✓     │    ✓    │    ✓    │   ✓    │   ✓    │
│ Write Tags          │    ✓     │    ✓    │    ✓    │   -    │   -    │
│ Acknowledge Alarms  │    ✓     │    ✓    │    ✓    │   ✓    │   ✓    │
│ Create Forms        │    ✓     │    ✓    │    ✓    │   -    │   -    │
│ Submit Form Data    │    ✓     │    ✓    │    ✓    │   ✓    │   ✓    │
│ Create Analyses     │    ✓     │    ✓    │    ✓    │   ✓    │   -    │
│ Create Dashboards   │    ✓     │    ✓    │    ✓    │   ✓    │   -    │
│ Create Reports      │    ✓     │    ✓    │    ✓    │   ✓    │   -    │
│ Create Formulas     │    ✓     │    ✓    │    ✓    │   -    │   -    │
│ Export Data         │    ✓     │    ✓    │    ✓    │   ✓    │   ✓    │
│ Manage Users        │    ✓     │    ✓    │    -    │   -    │   -    │
│ View Audit Log      │    ✓     │    ✓    │    ✓    │   -    │   -    │
│ System Settings     │    ✓     │    -    │    -    │   -    │   -    │
└─────────────────────┴──────────┴─────────┴─────────┴────────┴────────┘
```

---

# 11. Frontend Structure (Next.js 14 + Phase 2 Pages)

## 11.1 New Route Structure

```
src/app/
├── (public)/
│   └── login/
│
├── dashboard/              ← Enhanced with real-time
│
├── factory/
│   ├── [id]/
│   │   ├── page.tsx              # Factory overview
│   │   ├── plcs/                 # PLC management
│   │   │   ├── page.tsx          # PLC list
│   │   │   ├── [plcId]/
│   │   │   │   ├── page.tsx      # PLC detail
│   │   │   │   ├── tags/
│   │   │   │   ├── alarms/
│   │   │   │   └── monitoring/
│   │   │   └── new/
│   │   │       └── page.tsx      # Add PLC wizard
│   │   ├── tags/
│   │   │   ├── page.tsx          # Tag browser
│   │   │   ├── [tagId]/
│   │   │   │   ├── page.tsx      # Tag detail + history
│   │   │   │   └── analyze/      # Tag analysis
│   │   │   └── groups/
│   │   │       └── page.tsx      # Tag group management
│   │   ├── forms/
│   │   │   ├── page.tsx          # Form list
│   │   │   ├── [formId]/
│   │   │   │   ├── builder/      # Form builder
│   │   │   │   ├── submissions/  # Form submissions
│   │   │   │   └── analyze/      # Form data analysis
│   │   │   └── new/
│   │   │       └── page.tsx      # Create form
│   │   ├── data/
│   │   │   ├── page.tsx          # Data explorer
│   │   │   ├── datasets/         # Dataset management
│   │   │   ├── sources/          # Data source management
│   │   │   ├── warehouse/         # Data warehouse
│   │   │   └── queries/          # Saved queries
│   │   ├── analyze/
│   │   │   ├── page.tsx          # Analysis hub
│   │   │   ├── pivot/            # Pivot table builder
│   │   │   ├── chart/            # Chart builder
│   │   │   ├── formula/          # Formula builder
│   │   │   ├── new/              # New analysis wizard
│   │   │   └── [analysisId]/
│   │   │       ├── page.tsx      # Analysis view
│   │   │       └── edit/         # Edit analysis
│   │   ├── dashboards/
│   │   │   ├── page.tsx          # Dashboard list
│   │   │   ├── builder/          # Dashboard builder (drag & drop)
│   │   │   ├── [dashboardId]/
│   │   │   │   ├── page.tsx      # Dashboard view
│   │   │   │   ├── edit/         # Edit dashboard
│   │   │   │   └── fullscreen/   # TV/Kiosk mode
│   │   │   └── templates/        # Dashboard templates
│   │   ├── monitoring/
│   │   │   ├── page.tsx          # Monitoring center
│   │   │   ├── live/             # Live monitoring
│   │   │   ├── alarms/           # Alarm center
│   │   │   ├── health/           # System health
│   │   │   └── performance/      # Performance metrics
│   │   └── reports/
│   │       ├── page.tsx          # Report center
│   │       ├── [reportId]/
│   │       │   ├── page.tsx      # Report view
│   │       │   └── schedule/     # Report schedule
│   │       └── new/
│   │           └── page.tsx      # Create report
│
├── super-admin/              ← Super Admin area
│   ├── page.tsx
│   ├── plcs/                 # Global PLC management
│   ├── factories/            # Factory management (enhanced)
│   ├── monitoring/           # Global monitoring
│   └── analytics/            # Global analytics
│
└── profile/
    └── page.tsx
```

## 11.2 New Menu Structure

```
مدیریت کارخانه [{factory_name}]
├── داشبورد کارخانه
├── PLC‌ها
│   ├── لیست PLC‌ها
│   ├── افزودن PLC
│   ├── Tag‌ها
│   ├── گروه‌های Tag
│   └── آلارم‌ها
├── فرم‌ها
│   ├── لیست فرم‌ها
│   ├── طراحی فرم جدید
│   └── داده‌های فرم
├── داده‌ها
│   ├── کاوشگر داده
│   ├── دیتاست‌ها
│   ├── انبار داده
│   └── کوئری‌ها
├── تحلیل
│   ├── جدول محوری
│   ├── نمودار
│   ├── فرمول‌نویس
│   └── تحلیل‌های ذخیره شده
├── داشبوردها
│   ├── همه داشبوردها
│   ├── داشبورد جدید
│   └── قالب‌ها
├── مانیتورینگ
│   ├── مانیتورینگ زنده
│   ├── مرکز آلارم
│   └── سلامت سیستم
└── گزارشات
    ├── مرکز گزارشات
    ├── گزارش جدید
    └── زمانبندی گزارش
```

---

# 12. API Design

## 12.1 New API Endpoints

```
# PLC & IIoT
GET    /api/plcs/                         # List PLCs
POST   /api/plcs/                         # Create PLC
GET    /api/plcs/{id}/                    # PLC detail
PATCH  /api/plcs/{id}/                    # Update PLC
DELETE /api/plcs/{id}/                    # Delete PLC
POST   /api/plcs/{id}/scan/               # Trigger auto-scan
POST   /api/plcs/{id}/discover/           # Trigger auto-discovery
POST   /api/plcs/{id}/test/               # Test connection
GET    /api/plcs/{id}/status/             # PLC connection status
GET    /api/plcs/{id}/tags/               # List tags for PLC
POST   /api/plcs/{id}/tags/               # Create tag (or bulk)
POST   /api/plcs/{id}/tags/bulk/          # Bulk tag operations

GET    /api/tags/                         # Tag browser (filterable)
GET    /api/tags/{id}/                    # Tag detail
PATCH  /api/tags/{id}/                    # Update tag
DELETE /api/tags/{id}/                    # Delete tag
GET    /api/tags/{id}/history/            # Tag time-series history
POST   /api/tags/{id}/write/              # Write value to tag
GET    /api/tags/{id}/statistics/         # Tag statistics
GET    /api/tags/{id}/alarms/             # Tag alarm history
POST   /api/tags/bulk-read/              # Read multiple tags

GET    /api/tag-groups/                   # Tag group management
POST   /api/tag-groups/
PATCH  /api/tag-groups/{id}/
DELETE /api/tag-groups/{id}/

GET    /api/alarms/                       # Alarm center
PATCH  /api/alarms/{id}/                  # Acknowledge/resolve alarm
POST   /api/alarms/{id}/acknowledge/
POST   /api/alarms/{id}/resolve/

# Forms
GET    /api/forms/                        # List forms
POST   /api/forms/                        # Create form
GET    /api/forms/{id}/                   # Form detail with fields
PATCH  /api/forms/{id}/                   # Update form
DELETE /api/forms/{id}/                   # Delete form
POST   /api/forms/{id}/publish/           # Publish form
POST   /api/forms/{id}/submit/            # Submit form data
GET    /api/forms/{id}/submissions/       # List submissions
GET    /api/forms/{id}/submissions/{sid}  # Submission detail
POST   /api/forms/{id}/submissions/{sid}/approve/
POST   /api/forms/{id}/submissions/{sid}/reject/

# Data Warehouse
GET    /api/datasets/                     # List datasets
POST   /api/datasets/                     # Create dataset
GET    /api/datasets/{id}/                # Dataset detail
PATCH  /api/datasets/{id}/                # Update dataset
DELETE /api/datasets/{id}/
POST   /api/datasets/{id}/refresh/        # Refresh cache
POST   /api/datasets/{id}/query/          # Query dataset
GET    /api/datasets/{id}/schema/         # Get dataset schema
POST   /api/datasets/{id}/export/         # Export dataset

GET    /api/data-sources/
POST   /api/data-sources/
PATCH  /api/data-sources/{id}/
DELETE /api/data-sources/{id}/

# Analysis Engine
POST   /api/analyze/query/               # Generic analysis query
POST   /api/analyze/pivot/               # Pivot table query
POST   /api/analyze/aggregate/           # Aggregation query
POST   /api/analyze/timeseries/          # Time-series query
POST   /api/analyze/drill-down/          # Drill down
POST   /api/analyze/drill-through/       # Drill through

GET    /api/analyses/                     # Saved analyses
POST   /api/analyses/                     # Save analysis
GET    /api/analyses/{id}/
PATCH  /api/analyses/{id}/
DELETE /api/analyses/{id}/

# Charts
POST   /api/charts/render/               # Render chart data
POST   /api/charts/export/               # Export chart image
GET    /api/charts/types/                 # List available chart types
POST   /api/charts/embed/                 # Generate embed code

# Formulas
GET    /api/formulas/                     # List formulas
POST   /api/formulas/                     # Create formula
GET    /api/formulas/{id}/
PATCH  /api/formulas/{id}/
DELETE /api/formulas/{id}/
POST   /api/formulas/validate/           # Test/validate formula
POST   /api/formulas/evaluate/           # Evaluate formula with sample data
GET    /api/formulas/functions/          # List available functions

# Dashboards
GET    /api/dashboards/                   # List dashboards
POST   /api/dashboards/                   # Create dashboard
GET    /api/dashboards/{id}/
PATCH  /api/dashboards/{id}/
DELETE /api/dashboards/{id}/
POST   /api/dashboards/{id}/duplicate/
POST   /api/dashboards/{id}/save-version/
GET    /api/dashboards/{id}/versions/
GET    /api/dashboards/{id}/share/

GET    /api/widgets/                      # List widgets
POST   /api/widgets/                      # Add widget
PATCH  /api/widgets/{id}/
DELETE /api/widgets/{id}/

GET    /api/dashboard-templates/          # Dashboard templates
POST   /api/dashboard-templates/

# Monitoring
GET    /api/monitoring/live/             # Live monitoring data
GET    /api/monitoring/health/            # System health
GET    /api/monitoring/performance/       # Performance metrics
GET    /api/monitoring/heartbeat/         # Heartbeat status
GET    /api/monitoring/latency/           # Latency metrics

# Reports
GET    /api/reports/
POST   /api/reports/
GET    /api/reports/{id}/
PATCH  /api/reports/{id}/
DELETE /api/reports/{id}/
POST   /api/reports/{id}/generate/
POST   /api/reports/{id}/schedule/
DELETE /api/reports/{id}/schedule/

# WebSocket (real-time)
ws://host/ws/live/plc/{plc_id}/          # Live PLC data stream
ws://host/ws/live/tag/{tag_id}/          # Live tag value stream
ws://host/ws/live/alarms/                # Live alarm stream
ws://host/ws/live/dashboard/{id}/        # Live dashboard updates
ws://host/ws/monitoring/                 # Live monitoring feed
```

---

# 13. UI/UX Design Principles

## 13.1 Design System

| Element | Principle |
|---------|-----------|
| **Layout** | Responsive grid (12-col), max-w 1440px content area |
| **Typography** | Vazirmatn (Persian), JetBrains Mono (code), sizes: 12/14/16/20/24/32/48 |
| **Colors** | Primary blue (#2563eb), semantic: green (success), red (error/danger), amber (warning), slate (neutral) |
| **Spacing** | 4px base unit (4, 8, 12, 16, 20, 24, 32, 48, 64) |
| **Radius** | sm: 6px, md: 8px, lg: 12px, xl: 16px, full: 9999px |
| **Shadows** | sm, md, lg, xl with colored shadows for interactive states |
| **Glassmorphism** | Backdrop blur + semi-transparent backgrounds for overlays |
| **Animation** | 200-300ms ease-out, micro-interactions on hover/click |
| **Dark Mode** | Full dark theme with slate/gray base, blue accents |
| **RTL** | Full right-to-left support, mirror all layouts |

## 13.2 Page Layout Patterns

```
┌─────────────────────────────────────────────────────┐
│ Top Bar: Logo | Factory Selector | Search | Notif | Profile │
├──────────┬──────────────────────────────────────────┤
│ Sidebar  │  Page Content                             │
│ (Collaps) │  ┌──────────────────────────────────┐   │
│           │  │ Breadcrumb > Current Page        │   │
│           │  ├──────────────────────────────────┤   │
│ • Menu 1  │  │ Page Header + Actions             │   │
│ • Menu 2  │  ├──────────────────────────────────┤   │
│ • Menu 3  │  │                                  │   │
│           │  │  Content Area (scrollable)        │   │
│ • Menu 4  │  │                                  │   │
│           │  │                                  │   │
│           │  └──────────────────────────────────┘   │
└──────────┴──────────────────────────────────────────┘
```

## 13.3 Key Screen Wireframes

### PLC Dashboard
```
┌─────────────────────────────────────────────────────────────┐
│ [←] PLC-001: Reactor Line 1               [Edit] [Delete]   │
│ [Online ●] [Siemens S7-1500] [Firmware v2.1]                │
├──────────────┬──────────────┬──────────────┬───────────────┤
│  Tag Count   │  Health      │  Last Seen   │  Uptime       │
│  1,247       │  98.5%       │  2s ago      │  45d 12h      │
├──────────────┴──────────────┴──────────────┴───────────────┤
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Tag Browser                     Search [______] [Filter]│ │
│ │ ┌────────┬────────┬──────┬──────┬──────┬──────┬──────┐  │ │
│ │ │ Name   │ Value  │ Unit │ Qual │ Time │ Alarm│Status│  │ │
│ │ ├────────┼────────┼──────┼──────┼──────┼──────┼──────┤  │ │
│ │ │ Temp_1 │ 145.2  │ °C   │ Good │ 14:32│ ███  │ ○    │  │ │
│ │ │ Press_1│ 12.5   │ bar  │ Good │ 14:32│      │ ○    │  │ │
│ │ │ Level_1│ 78.3   │ %    │ Good │ 14:32│      │ ○    │  │ │
│ │ │ Flow_1 │ 450.0  │ L/m  │ Bad  │ 14:31│ ███  │ ○    │  │ │
│ │ └────────┴────────┴──────┴──────┴──────┴──────┴──────┘  │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

### Dashboard Builder
```
┌─────────────────────────────────────────────────────────────┐
│ Factory A Dashboard                [Edit] [Add Widget] [Save]│
├──────────────┬──────────────┬──────────────┬───────────────┤
│ [Widget Bar] │ Drag widgets from here to canvas             │
│ ┌Chart ────┐ │ ┌──────────┐          ┌──────────────────┐  │
│ │Table     │ │ │ KPI      │          │ Chart: Production│  │
│ │KPI       │ │ │ 1,247    │          │   Line Chart     │  │
│ │Gauge     │ │ │ Units    │          │                  │  │
│ │Text      │ │ └──────────┘          │  ▁▄▆█▇▅▃▁        │  │
│ │Image     │ │                       │                  │  │
│ └──────────┘ │ ┌────────────────────┐│                  │  │
│              │ │ Table: Top Defects ││                  │  │
│              │ │ Defect A  45       ││                  │  │
│              │ │ Defect B  32       ││                  │  │
│              │ └────────────────────┘└──────────────────┘  │
└──────────────┴─────────────────────────────────────────────┘
```

---

# 14. Microservice Architecture (Future State)

## 14.1 Service Boundaries

| Service | Responsibility | Tech |
|---------|---------------|------|
| **API Gateway** | Routing, Auth, Rate Limiting | Nginx + Django |
| **Auth Service** | JWT, OAuth2, RBAC | Django (existing) |
| **PLC Connector** | MQTT, protocol adapters | Python asyncio |
| **Data Pipeline** | Validation, cleaning, transformation | Python + Kafka |
| **Stream Processor** | Real-time aggregations, window functions | Python + Redis Streams |
| **Warehouse Service** | Query execution, materialized views | Django + DuckDB |
| **Analysis Service** | Pivot, aggregation, drill-down | Python (stateless) |
| **Chart Service** | Chart data transformation | Python (stateless) |
| **Formula Service** | Formula parsing and execution | Python + math.js |
| **Dashboard Service** | Dashboard CRUD, layout management | Django |
| **Monitoring Service** | Health checks, heartbeat, metrics | Django + Prometheus |
| **Notification Service** | Alerts, email, SMS, push | Django (existing) |
| **Report Service** | Report generation, scheduling | Django + Celery |
| **File Service** | File upload, storage, processing | Django + S3 |

## 14.2 Communication Patterns

```
┌──────────┐     HTTP/REST     ┌──────────┐
│ Service A │◄──────────────►│ Service B │
└──────────┘                 └──────────┘
     │                            │
     │     ┌──────────┐          │
     ├────►│  Redis    │◄─────────┤
     │     │  Pub/Sub  │          │
     │     └──────────┘          │
     │                            │
     │     ┌──────────┐          │
     └────►│RabbitMQ  │◄─────────┘
           │  Queue   │
           └──────────┘
```

---

# 15. UI/UX Pages (Complete List)

| # | Page | URL | Audience | Dynamic |
|---|------|-----|----------|---------|
| 1 | **PLC List** | `/factory/:id/plcs` | Admin | Yes |
| 2 | **PLC Detail** | `/factory/:id/plcs/:plcId` | Admin | Yes |
| 3 | **Add PLC Wizard** | `/factory/:id/plcs/new` | Super Admin | Yes |
| 4 | **Tag Browser** | `/factory/:id/tags` | All | Yes |
| 5 | **Tag Detail** | `/factory/:id/tags/:tagId` | All | Yes |
| 6 | **Tag Groups** | `/factory/:id/tags/groups` | Admin | Yes |
| 7 | **Alarm Center** | `/factory/:id/monitoring/alarms` | All | Live |
| 8 | **Form List** | `/factory/:id/forms` | All | Yes |
| 9 | **Form Builder** | `/factory/:id/forms/new` | Admin | Yes |
| 10 | **Form Submissions** | `/factory/:id/forms/:formId/submissions` | All | Yes |
| 11 | **Data Explorer** | `/factory/:id/data` | Analyst | Yes |
| 12 | **Dataset Manager** | `/factory/:id/data/datasets` | Analyst | Yes |
| 13 | **Data Warehouse** | `/factory/:id/data/warehouse` | Analyst | Yes |
| 14 | **Pivot Table Builder** | `/factory/:id/analyze/pivot` | Analyst | Yes |
| 15 | **Chart Builder** | `/factory/:id/analyze/chart` | Analyst | Yes |
| 16 | **Formula Builder** | `/factory/:id/analyze/formula` | Analyst | Yes |
| 17 | **Dashboard List** | `/factory/:id/dashboards` | All | Yes |
| 18 | **Dashboard Builder** | `/factory/:id/dashboards/builder` | All | Yes |
| 19 | **Dashboard View** | `/factory/:id/dashboards/:id` | All | Live |
| 20 | **Dashboard TV Mode** | `/factory/:id/dashboards/:id/tv` | All | Live |
| 21 | **Monitoring Center** | `/factory/:id/monitoring` | All | Live |
| 22 | **Live Monitoring** | `/factory/:id/monitoring/live` | All | Live |
| 23 | **System Health** | `/factory/:id/monitoring/health` | Admin | Yes |
| 24 | **Report Center** | `/factory/:id/reports` | All | Yes |
| 25 | **Report Builder** | `/factory/:id/reports/new` | Analyst | Yes |
| 26 | **Super Admin: Global PLCs** | `/super-admin/plcs` | Super Admin | Yes |
| 27 | **Super Admin: Global Monitoring** | `/super-admin/monitoring` | Super Admin | Yes |
| 28 | **Super Admin: Global Analytics** | `/super-admin/analytics` | Super Admin | Yes |

---

# 16. Development Roadmap

## Phase 2a — Core Platform (2-3 weeks)
| Step | Module | Deliverable |
|------|--------|-------------|
| 1 | Models + DB | All Phase 2 models, migrations, SQL |
| 2 | PLC Core | PLC CRUD, Tag CRUD, Tag Groups, Auto-discovery |
| 3 | MQTT Engine | MQTT client, message handler, live value update |
| 4 | Protocol Adapters | OPC UA adapter (first), S7 adapter |
| 5 | Data Pipeline | Validation, quality, anomaly detection |
| 6 | Tag History | Time-series storage, TimescaleDB hypertable |
| 7 | Alarm Engine | Alarm detection, notification, history |
| 8 | Basic Monitoring | Live status, heartbeat, health checks |

## Phase 2b — Data & Analytics (2-3 weeks)
| Step | Module | Deliverable |
|------|--------|-------------|
| 9 | Form Builder | Form CRUD, dynamic field types, form renderer |
| 10 | Form Data Pipeline | Form submission → Warehouse pipeline |
| 11 | Data Warehouse | Datasets, data sources, query builder |
| 12 | Analysis Engine | Pivot table, aggregations, drill-down |
| 13 | Chart Engine | First 20 chart types, interactive features |
| 14 | Formula Engine | Parser, executor, built-in functions |

## Phase 2c — Dashboard & UX (2-3 weeks)
| Step | Module | Deliverable |
|------|--------|-------------|
| 15 | Dashboard Builder | Grid system, widget management |
| 16 | Widget Library | First 10 widget types |
| 17 | Real-time Updates | WebSocket, live chart updates |
| 18 | Export Engine | PDF, Excel, CSV, Image export |
| 19 | UI Polish | Animations, themes, responsive design |
| 20 | Advanced RBAC | Phase 2 permission matrix |
| 21 | Localization | Full RTL Persian, English support |

## Phase 2d — Enterprise Features (1-2 weeks)
| Step | Module | Deliverable |
|------|--------|-------------|
| 22 | Report Engine | Report templates, scheduling, distribution |
| 23 | Advanced Charts | Heatmap, 3D, candlestick, network |
| 24 | PLC Protocol Expansion | Beckhoff, Allen-Bradley, Modbus |
| 25 | Performance Optimization | Caching, query optimization, indexing |
| 26 | Testing | Unit tests, integration tests, load tests |
| 27 | Documentation | API docs, user guide, admin guide |

---

# 17. Key Design Decisions

## Why TimescaleDB for Time-Series?
- PostgreSQL native (no new DB to manage)
- Hypertables for automatic partitioning
- Continuous aggregates for pre-computed rollups
- Compression (90%+ storage savings)
- Retention policies for automatic data lifecycle
- Full SQL support (JOIN with relational data)

## Why DuckDB for Analytics?
- In-process OLAP engine (no server needed)
- Columnar storage for fast aggregations
- Full SQL support (window functions, pivot)
- Zero configuration (embedded in Python)
- 10-100x faster than PostgreSQL for OLAP queries
- Direct query on Parquet/CSV files

## Why EMQX for MQTT?
- 5M+ concurrent connections per cluster
- Built-in rule engine for data transformation
- Hot upgrade without disconnection
- MQTT 5.0, MQTT over WebSocket, HTTPS
- Shared subscription for load balancing
- Enterprise features: auth, ACL, audit

## Why Separate Data Pipeline?
- Decouple data ingestion from storage
- Support multiple data sources (PLC, Form, API, CSV)
- Ensure data quality before storage
- Enable replay/reprocessing
- Scale ingestion independently
- Handle backpressure during network issues

---

# 18. Security Considerations

| Concern | Solution |
|---------|----------|
| PLC Credentials | Encrypted at rest (AES-256-GCM) |
| MQTT TLS | TLS 1.3 for all MQTT connections |
| Tag Write Protection | RBAC per-tag write permissions |
| Data at Rest | Encrypted database volumes |
| Data in Transit | TLS 1.3 for all HTTP/WS/MQTT |
| Audit Trail | All PLC operations logged |
| IP Restriction | PLC connections only from trusted networks |
| Rate Limiting | API rate limiting per tenant |
| Session Control | Max concurrent sessions per user |
| Input Validation | Strict validation on all tag/form data |
| SQL Injection | ORM-based queries, parameterized SQL |
| XSS | React JSX auto-escaping, CSP headers |

---

# 19. Frontend Component Architecture

```
src/
├── components/
│   ├── plc/
│   │   ├── PLCList.tsx            # PLC table with status indicators
│   │   ├── PLCCard.tsx            # PLC summary card
│   │   ├── PLCForm.tsx            # PLC add/edit form
│   │   ├── PLCWizard.tsx          # Multi-step PLC setup wizard
│   │   ├── PLCStatus.tsx          # Online/offline indicator
│   │   ├── PLCConnector.tsx       # Connection test panel
│   │   └── PLCSelector.tsx        # PLC dropdown selector
│   │
│   ├── tags/
│   │   ├── TagBrowser.tsx         # Tag list with real-time values
│   │   ├── TagDetail.tsx          # Tag full detail view
│   │   ├── TagForm.tsx            # Tag add/edit form
│   │   ├── TagHistory.tsx         # Time-series chart
│   │   ├── TagValue.tsx           # Live tag value display
│   │   ├── TagGroupTree.tsx       # Hierarchical tag groups
│   │   └── TagImport.tsx          # Bulk tag import
│   │
│   ├── forms/
│   │   ├── FormList.tsx
│   │   ├── FormBuilder.tsx        # Drag & drop form designer
│   │   ├── FormRenderer.tsx       # Dynamic form renderer
│   │   ├── FormField.tsx          # Individual field editor
│   │   ├── FieldPalette.tsx       # Available field types
│   │   └── FormSubmissions.tsx    # Submission table
│   │
│   ├── data/
│   │   ├── DatasetList.tsx
│   │   ├── DataExplorer.tsx       # SQL-like query explorer
│   │   ├── SchemaView.tsx         # Dataset schema display
│   │   └── DataSourceForm.tsx
│   │
│   ├── analyze/
│   │   ├── PivotBuilder.tsx       # Drag-drop pivot builder
│   │   ├── PivotTable.tsx         # Rendered pivot table
│   │   ├── ChartBuilder.tsx       # Chart configuration
│   │   ├── ChartPreview.tsx       # Live chart preview
│   │   ├── FormulaEditor.tsx      # Formula code editor
│   │   ├── FunctionList.tsx       # Available functions
│   │   └── AnalysisToolbar.tsx    # Common analysis toolbar
│   │
│   ├── dashboards/
│   │   ├── DashboardGrid.tsx      # React-grid-layout wrapper
│   │   ├── DashboardToolbar.tsx   # Edit/add/save controls
│   │   ├── WidgetLibrary.tsx      # Draggable widget palette
│   │   ├── WidgetConfig.tsx       # Widget settings panel
│   │   ├── WidgetFrame.tsx        # Widget container shell
│   │   └── widgets/
│   │       ├── ChartWidget.tsx
│   │       ├── TableWidget.tsx
│   │       ├── KPIWidget.tsx
│   │       ├── GaugeWidget.tsx
│   │       ├── AlarmWidget.tsx
│   │       ├── LiveValueWidget.tsx
│   │       ├── ImageWidget.tsx
│   │       ├── VideoWidget.tsx
│   │       ├── MapWidget.tsx
│   │       ├── TextWidget.tsx
│   │       └── IframeWidget.tsx
│   │
│   ├── monitoring/
│   │   ├── LiveDashboard.tsx      # Real-time monitoring grid
│   │   ├── AlarmCenter.tsx        # Alarm list with filters
│   │   ├── AlarmCard.tsx          # Alarm notification card
│   │   ├── HealthDashboard.tsx    # System health overview
│   │   ├── PerformanceChart.tsx   # Performance metrics
│   │   └── HeartbeatIndicator.tsx # Pulse indicator
│   │
│   └── reports/
│       ├── ReportList.tsx
│       ├── ReportBuilder.tsx
│       ├── ReportViewer.tsx
│       └── ReportScheduler.tsx
```

---

# 20. Performance & Scalability

## Throughput Targets

| Metric | Target |
|--------|--------|
| PLC data points/second | 100,000+ per instance |
| Tag history query (30 days) | < 500ms |
| Pivot table (1M rows) | < 2s |
| Chart render (100K points) | < 1s |
| Dashboard load (10 widgets) | < 2s |
| Concurrent users | 500+ per instance |
| Form submissions/second | 1,000+ |

## Scaling Strategies

```
Horizontal Scaling:
  API Gateway → Multiple Django instances behind load balancer
  MQTT Broker → EMQX cluster (3+ nodes)
  Database → PostgreSQL read replicas
  Cache → Redis Cluster
  Queue → RabbitMQ cluster

Vertical Scaling:
  Data Pipeline → Increase workers
  Stream Processor → Increase partitions
  Aggregation → Pre-compute with continuous aggregates

Caching Layers:
  L1: Browser cache (Service Worker)
  L2: Redis (API responses, queries)
  L3: Database query cache
  L4: Materialized views (pre-computed)

Optimization:
  → Denormalize tag current values (avoid history query for live)
  → Partition tag history by time AND tag_id
  → Continuous aggregates for common time windows
  → Read replicas for analytical queries
  → Connection pooling for PLC connections
```

---

*This document defines the complete architecture for FactoryOS Phase 2 — Industrial Data Platform. 
The total scope includes 9 new Django apps, 35+ new frontend pages, 11 database modules, 
5 processing engines, and full multi-tenant RBAC.*
