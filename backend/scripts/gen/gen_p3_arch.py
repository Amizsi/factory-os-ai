"""
FactoryOS Phase 3 Architecture Document Generator
Generates FACTORYOS-PHASE3-ARCHITECTURE.md
"""
import os

OUTPUT = "FACTORYOS-PHASE3-ARCHITECTURE.md"

sections = []

def sec(title, body):
    sections.append({"title": title, "body": body})

# ════════════════════════════════════════════════
# COVER
# ════════════════════════════════════════════════
sec("COVER", """# FactoryOS Phase 3 — Enterprise Alarm, Incident, Workflow & CAPA Engine

> **Document Version:** 1.0
> **Authors:** Enterprise Software Architect, Industrial Automation Architect, SCADA Architect,
> PLC Engineer, MQTT Engineer, Workflow Architect, Notification Architect,
> Incident Management Expert, UI/UX Lead, Frontend Lead, Backend Lead,
> Database Architect, Security Architect, Product Manager
> **Date:** July 2026

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [System Architecture](#2-system-architecture)
3. [Alarm & Notification Engine](#3-alarm--notification-engine)
4. [Rule Builder Engine](#4-rule-builder-engine)
5. [Condition & Trigger Engine](#5-condition--trigger-engine)
6. [Notification Channels & Delivery](#6-notification-channels--delivery)
7. [Lock Screen Workflow](#7-lock-screen-workflow)
8. [Incident Management](#8-incident-management)
9. [Checklist Engine](#9-checklist-engine)
10. [CAPA Engine](#10-capa-engine)
11. [Workflow Engine](#11-workflow-engine)
12. [Escalation Engine](#12-escalation-engine)
13. [Shift Awareness](#13-shift-awareness)
14. [Reminder Engine](#14-reminder-engine)
15. [Database Schema & ERD](#15-database-schema--erd)
16. [API Design](#16-api-design)
17. [Frontend Architecture](#17-frontend-architecture)
18. [Dashboard & Analytics](#18-dashboard--analytics)
19. [Logs & Audit](#19-logs--audit)
20. [Permissions & Security](#20-permissions--security)
21. [Templates](#21-templates)
22. [UI/UX Design Language](#22-uiux-design-language)
23. [Development Roadmap](#23-development-roadmap)

---
""")

# ════════════════════════════════════════════════
# 1. EXECUTIVE SUMMARY
# ════════════════════════════════════════════════
sec("1. Executive Summary", """
## 1.1 Vision

Build the most comprehensive industrial **Alarm, Notification, Incident, Workflow, and CAPA engine** in the market — capable of handling hundreds of factories, millions of tags, and billions of events with sub-second latency.

## 1.2 Philosophy

- **Zero-code rule building** — Every rule, condition, and workflow is configurable through a drag-and-drop graphical interface
- **Unified event model** — Every component in the system (PLC, Tag, Form, Dashboard, API, etc.) produces the same event type
- **End-to-end traceability** — Every alarm from creation to resolution is fully logged, analyzable, and auditable
- **Industrial-grade reliability** — Designed for mission-critical environments where missed alarms cost lives or millions

## 1.3 Scope

| Component | Description |
|-----------|-------------|
| **Alarm Engine** | Rule-based alarm generation from any data source |
| **Rule Builder** | Graphical drag-and-drop rule definition (no-code) |
| **Notification Engine** | Multi-channel delivery with escalation |
| **Incident Management** | Full lifecycle incident tracking |
| **Checklist Engine** | Dynamic checklists per alarm/incident |
| **CAPA** | Corrective & Preventive Action with RCA |
| **Workflow Engine** | Graphical approval/escalation workflows |
| **Escalation Engine** | Time-based multi-level escalation |
| **Shift Awareness** | Smart notification routing by shift |
| **Reminder Engine** | Recurring reminders and snooze |
| **Alarm Dashboard** | Real-time monitoring and analytics |
| **Lock Screen** | Mandatory acknowledgment workflows |

## 1.4 Key Metrics (Target)

| Metric | Target |
|--------|--------|
| Max events/second | 100,000+ |
| Alarm creation latency | < 50ms |
| Notification delivery | < 100ms (in-app), < 5s (SMS) |
| Max concurrent users | 10,000+ |
| Supported factories | 500+ |
| Max rules per tenant | Unlimited |
| Max escalations per alarm | Unlimited |
| Uptime | 99.999% |
""")

# ════════════════════════════════════════════════
# 2. SYSTEM ARCHITECTURE
# ════════════════════════════════════════════════
sec("2. System Architecture", """
## 2.1 High-Level Architecture

```
                                    Data Sources
  PLC | MQTT | Tag | Form | Chart | Dashboard | API | Webhook | User | Scheduler | System
                                      |
                                      v
                          Event Ingestion Layer
                    +------------------+------------------+
                    |  Event Bus       |  Event Normalizer |
                    |  (Redis Streams) |                   |
                    +------------------+------------------+
                    |  Event Enricher  |                   |
                    |  (factory, user, shift, context)     |
                    +--------------------------------------+
                                      |
                                      v
                          Rule Evaluation Engine
                    +------------------+------------------+
                    |  Rule Matcher    |  Condition Eval   |
                    +------------------+------------------+
                    |  Expression Eval |  Pattern Detect   |
                    |  (math.js)       |                   |
                    +------------------+------------------+
                    |  Threshold       |  Anomaly Detect   |
                    |  Engine          |  (ML-based)       |
                    +--------------------------------------+
                                      |
                                      v
                        Alarm & Incident Engine
                    +------------------+------------------+
                    |  Alarm Generator |  Severity Class   |
                    +------------------+------------------+
                    |  Incident Creator|  (auto-create)    |
                    +--------------------------------------+
                                      |
                                      v
                      Workflow & Notification Engine
                    +------------------+------------------+
                    |  Workflow Exec   |  Escalation Eng   |
                    +------------------+------------------+
                    |  Notification    |  Lock Screen Mgr  |
                    |  Dispatcher      |                   |
                    +------------------+------------------+
                    |  Checklist Eng   |  Reminder Eng     |
                    +--------------------------------------+
                                      |
                                      v
                         CAPA & Resolution Engine
                    +------------------+------------------+
                    |  RCA Engine      |  Action Plan Mgr  |
                    |  (5-Why, Fish)   |                   |
                    +------------------+------------------+
                    |  Verification    |                   |
                    |  Engine          |                   |
                    +--------------------------------------+
                                      |
                                      v
                              Storage Layer
            +----------+ +----------+ +------------------+
            | Timescale| |PostgreSQL| | Redis + ES       |
            | DB       | | (Alarms) | | (cache + logs)   |
            +----------+ +----------+ +------------------+
                                      |
                                      v
                         API Layer (REST + WebSocket)
            +----------+ +----------+ +------------------+
            | Alarm    | | Incident | | Workflow         |
            | API      | | API      | | API              |
            +----------+ +----------+ +------------------+
            | Analytics| | Notific  | | WebSocket (live) |
            +-------------------------------------------+
                                      |
                                      v
                     Frontend (Next.js 14 + Tailwind + shadcn)
            +----------+ +----------+ +------------------+
            | Rule     | | Alarm    | | Incident Mgmt    |
            | Builder  | | Dashboard| | Center           |
            +----------+ +----------+ +------------------+
            | Workflow | | Notific  | | Analytics        |
            | Designer | | Center   | | & Reports        |
            +-------------------------------------------+
```

## 2.2 Microservice Architecture

| Service | Responsibility | Instances | Tech Stack |
|---------|---------------|-----------|------------|
| **event-ingester** | Receive, normalize, enrich events | 10+ | Python + Redis Streams |
| **rule-evaluator** | Evaluate rules against event stream | 20+ | Python + Celery |
| **alarm-generator** | Create/update alarms in DB | 10+ | Python + PostgreSQL |
| **incident-manager** | Full incident lifecycle | 5+ | Python + PostgreSQL |
| **workflow-executor** | Execute workflow steps + state machine | 10+ | Python + Redis |
| **notification-dispatcher** | Multi-channel delivery with templates | 10+ | Python + Celery |
| **escalation-engine** | Time-based multi-level escalation | 5+ | Python + Redis |
| **capa-engine** | CAPA lifecycle | 3+ | Python + PostgreSQL |
| **checklist-engine** | Dynamic checklist management | 3+ | Python + PostgreSQL |
| **lock-screen-manager** | Lock screen session handling | 5+ | Python + WebSocket |
| **analytics-aggregator** | Real-time KPI calculations | 5+ | Python + DuckDB |

## 2.3 Unified Event Model

Every event in the system follows this schema:

```json
{
  "id": "evt_xxxxxxxxxxxx",
  "source_type": "plc | tag | mqtt | form | chart | api | webhook | user | scheduler | system | custom",
  "source_id": "uuid",
  "source_name": "دمای کوره خط ۱",
  "tenant_id": "uuid",
  "factory_id": "uuid",
  "factory_name": "کارخانه فولاد اهواز",
  "timestamp": "2026-07-29T14:30:00.000Z",
  "value": 185.5,
  "previous_value": 182.3,
  "unit": "°C",
  "quality": "good | bad | uncertain",
  "severity": "info | success | notice | warning | error | critical | emergency | disaster",
  "category": "temperature | pressure | vibration | production | quality | maintenance | security | system",
  "sub_category": "oven_temp | line_speed | motor_vibration",
  "tags": ["oven", "line_1", "critical_equipment"],
  "metadata": {},
  "raw_payload": {}
}
```

## 2.4 Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Event Bus** | Redis Streams | High-throughput event ingestion |
| **Database** | PostgreSQL + TimescaleDB | Alarms, incidents, time-series events |
| **Cache** | Redis | Active alarms, sessions, queues |
| **Search** | Elasticsearch | Full-text search on logs & incidents |
| **Queue** | RabbitMQ / Redis | Async worker dispatch |
| **Scheduler** | Celery Beat | Cron-based rule evaluation |
| **ML** | TensorFlow / PyTorch | Anomaly detection models |
| **Storage** | MinIO / S3 | Attachments (photos, videos, files) |
| **API** | Django REST Framework | REST + WebSocket |
| **Frontend** | Next.js 14 + Tailwind + shadcn | UI |
""")

# ════════════════════════════════════════════════
# 3. ALARM & NOTIFICATION ENGINE
# ════════════════════════════════════════════════
sec("3. Alarm & Notification Engine", """
## 3.1 Alarm Lifecycle

```
Event Occurs
    |
    v
+-----------------+
|  Rule Matching  |-- No --> Ignored
+--------+--------+
         | Yes
         v
+-----------------+
| Severity Class   |
+--------+--------+
         |
         v
+-----------------+
| Alarm Created   |  Status: OPEN
| or Updated      |
+--------+--------+
         |
         v
+-----------------+
| Notification &  |-- See Notification Flow
| Workflow Start  |
+--------+--------+
         |
         v
+-----------------+
| Acknowledged    |  Status: ACKNOWLEDGED
+--------+--------+
         |
         v
+-----------------+
| In Progress     |  Status: IN_PROGRESS
+--------+--------+
         |
         v
+-----------------+
| Resolved        |  Status: RESOLVED
+--------+--------+
         |
         v
+-----------------+
| Closed / Verify |  Status: CLOSED
+-----------------+
```

## 3.2 Alarm States

| State | Description | Transitions |
|-------|-------------|-------------|
| `OPEN` | Alarm created, not acknowledged | ACKNOWLEDGED, ESCALATED |
| `ACKNOWLEDGED` | User has seen and acknowledged | IN_PROGRESS, ESCALATED |
| `IN_PROGRESS` | Being investigated | RESOLVED, ESCALATED |
| `RESOLVED` | Fix applied, pending verification | CLOSED, REOPENED |
| `CLOSED` | Verified and closed | REOPENED |
| `ESCALATED` | Sent to higher level | ACKNOWLEDGED, IN_PROGRESS |
| `REOPENED` | Re-occurred | ACKNOWLEDGED, IN_PROGRESS |
| `SHELVED` | Temporarily snoozed | OPEN, ACKNOWLEDGED |

## 3.3 Alarm Severity Levels

| Level | Color | SLA | Description |
|-------|-------|-----|-------------|
| `DISASTER` | #000000 | 1 min | Catastrophic, plant-wide |
| `EMERGENCY` | #DC2626 | 5 min | Life/equipment danger |
| `CRITICAL` | #EA580C | 15 min | Production stopped |
| `ERROR` | #F59E0B | 30 min | Process deviation |
| `WARNING` | #EAB308 | 1 hr | Potential issue |
| `NOTICE` | #3B82F6 | 4 hr | Information |
| `INFO` | #6B7280 | 24 hr | General info |
| `SUCCESS` | #22C55E | -- | Resolved |

## 3.4 Alarm Deduplication

Rules for preventing alarm storms:
1. **Hysteresis** — Deadband around threshold (e.g., 180C trigger, 175C clear)
2. **Debounce** — N consecutive matches before triggering
3. **Cooldown** — Minimum time between same alarm
4. **Flapping Detection** — Auto-shelve if toggling rapidly
5. **Suppression** — Parent alarm suppresses children
""")

# ════════════════════════════════════════════════
# 15. DATABASE SCHEMA
# ════════════════════════════════════════════════
sec("15. Database Schema & ERD", """
## 15.1 Core Tables

### alarms
```sql
CREATE TABLE alarms (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(50) NOT NULL,              -- ALM-20260729-0001
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    factory_id UUID REFERENCES factories(id),
    rule_id UUID REFERENCES alarm_rules(id),
    
    title VARCHAR(500) NOT NULL,
    description TEXT,
    source_type VARCHAR(50) NOT NULL,        -- plc, tag, form, api, ...
    source_id VARCHAR(255),
    source_name VARCHAR(500),
    
    severity VARCHAR(20) NOT NULL,           -- info, warning, error, critical, emergency, disaster
    status VARCHAR(20) NOT NULL DEFAULT 'open',  -- open, acknowledged, in_progress, resolved, closed, escalated, shelved
    category VARCHAR(100),
    sub_category VARCHAR(100),
    
    value DOUBLE PRECISION,
    previous_value DOUBLE PRECISION,
    unit VARCHAR(50),
    quality VARCHAR(20),
    
    acknowledged_by UUID REFERENCES users(id),
    acknowledged_at TIMESTAMPTZ,
    assigned_to UUID REFERENCES users(id),
    assigned_at TIMESTAMPTZ,
    
    resolved_by UUID REFERENCES users(id),
    resolved_at TIMESTAMPTZ,
    resolution_note TEXT,
    
    closed_by UUID REFERENCES users(id),
    closed_at TIMESTAMPTZ,
    
    incident_id UUID REFERENCES incidents(id),
    workflow_instance_id UUID REFERENCES workflow_instances(id),
    
    escalation_level INTEGER DEFAULT 0,
    is_suppressed BOOLEAN DEFAULT FALSE,
    is_flapping BOOLEAN DEFAULT FALSE,
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    
    metadata JSONB DEFAULT '{}',
    tags TEXT[] DEFAULT '{}'
);

CREATE INDEX idx_alarms_tenant_status ON alarms(tenant_id, status);
CREATE INDEX idx_alarms_factory ON alarms(factory_id);
CREATE INDEX idx_alarms_severity ON alarms(severity);
CREATE INDEX idx_alarms_created ON alarms(created_at DESC);
CREATE INDEX idx_alarms_source ON alarms(source_type, source_id);
```

### incidents
```sql
CREATE TABLE incidents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(50) NOT NULL UNIQUE,        -- INC-20260729-0001
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    factory_id UUID REFERENCES factories(id),
    
    title VARCHAR(500) NOT NULL,
    description TEXT,
    severity VARCHAR(20) NOT NULL,
    priority VARCHAR(5) NOT NULL,            -- P1, P2, P3, P4, P5
    category VARCHAR(100),
    sub_category VARCHAR(100),
    
    status VARCHAR(20) NOT NULL DEFAULT 'open',
        -- open, investigating, resolved, closed, reopened
    
    reported_by UUID REFERENCES users(id),
    assigned_to UUID REFERENCES users(id),
    assigned_by UUID REFERENCES users(id),
    
    start_time TIMESTAMPTZ,
    end_time TIMESTAMPTZ,
    duration_seconds INTEGER,
    
    downtime_minutes INTEGER,
    cost_estimate NUMERIC(15,2),
    impact_description TEXT,
    
    root_cause TEXT,
    root_cause_category VARCHAR(100),
    corrective_action TEXT,
    preventive_action TEXT,
    
    sla_deadline TIMESTAMPTZ,
    sla_breached BOOLEAN DEFAULT FALSE,
    
    capa_id UUID REFERENCES capa(id),
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    
    metadata JSONB DEFAULT '{}',
    tags TEXT[] DEFAULT '{}'
);

CREATE INDEX idx_incidents_tenant ON incidents(tenant_id, status);
CREATE INDEX idx_incidents_priority ON incidents(priority);
CREATE INDEX idx_incidents_created ON incidents(created_at DESC);
```

### alarm_rules (Rule Builder)
```sql
CREATE TABLE alarm_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    factory_id UUID REFERENCES factories(id),
    
    name VARCHAR(200) NOT NULL,
    description TEXT,
    enabled BOOLEAN DEFAULT TRUE,
    
    source_type VARCHAR(50) NOT NULL,
    source_filter JSONB,                     -- {"plc_ids": [...], "tag_pattern": "oven_*"}
    
    severity VARCHAR(20) NOT NULL DEFAULT 'warning',
    category VARCHAR(100),
    sub_category VARCHAR(100),
    
    condition_tree JSONB NOT NULL,           -- Nested AND/OR/NOT condition tree
    trigger_types TEXT[] NOT NULL,
    
    auto_create_incident BOOLEAN DEFAULT FALSE,
    incident_template_id UUID,
    workflow_id UUID REFERENCES workflow_templates(id),
    checklist_template_id UUID,
    lock_screen_config JSONB,
    
    notification_targets JSONB,              -- Array of target configs
    
    cooldown_seconds INTEGER DEFAULT 300,
    debounce_count INTEGER DEFAULT 1,
    hysteresis DOUBLE PRECISION,
    
    schedule JSONB,                          -- {"enabled": true, "cron": "...", "timezone": "Asia/Tehran"}
    shift_filter JSONB,                      -- {"shift_ids": [...]}
    
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_rules_tenant ON alarm_rules(tenant_id);
CREATE INDEX idx_rules_enabled ON alarm_rules(enabled) WHERE enabled = TRUE;
```

### workflow_templates & workflow_instances
```sql
CREATE TABLE workflow_templates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    name VARCHAR(200) NOT NULL,
    description TEXT,
    steps JSONB NOT NULL,                    -- [{order, type, assignee, timeout, actions}]
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE workflow_instances (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    template_id UUID REFERENCES workflow_templates(id),
    alarm_id UUID REFERENCES alarms(id),
    incident_id UUID REFERENCES incidents(id),
    current_step INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT 'active',
    started_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    metadata JSONB DEFAULT '{}'
);

CREATE TABLE workflow_step_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    instance_id UUID REFERENCES workflow_instances(id),
    step_order INTEGER NOT NULL,
    step_type VARCHAR(50),
    assigned_to UUID REFERENCES users(id),
    action VARCHAR(50),                      -- approve, reject, escalate, comment, delegate
    action_by UUID REFERENCES users(id),
    comment TEXT,
    action_at TIMESTAMPTZ DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'
);
```

### checklists
```sql
CREATE TABLE checklist_templates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    name VARCHAR(200) NOT NULL,
    description TEXT,
    items JSONB NOT NULL,                     -- [{order, type, label, required, options}]
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE checklist_instances (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    template_id UUID REFERENCES checklist_templates(id),
    alarm_id UUID REFERENCES alarms(id),
    incident_id UUID REFERENCES incidents(id),
    status VARCHAR(20) DEFAULT 'pending',
    assigned_to UUID REFERENCES users(id),
    started_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    responses JSONB DEFAULT '[]'              -- [{item_id, value, timestamp, attachment_url}]
);
```

### capa
```sql
CREATE TABLE capa (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(50) NOT NULL UNIQUE,        -- CAPA-20260729-0001
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    incident_id UUID REFERENCES incidents(id),
    
    type VARCHAR(20) NOT NULL,                -- corrective, preventive
    title VARCHAR(500) NOT NULL,
    description TEXT,
    
    severity VARCHAR(20),
    status VARCHAR(20) DEFAULT 'open',
    
    root_cause TEXT,
    root_cause_method VARCHAR(50),           -- 5_why, fishbone, fault_tree
    root_cause_data JSONB,
    
    action_plan JSONB,                        -- [{order, action, owner, deadline, status}]
    
    verification_method TEXT,
    verified_by UUID REFERENCES users(id),
    verified_at TIMESTAMPTZ,
    verification_result VARCHAR(50),
    
    approved_by UUID REFERENCES users(id),
    approved_at TIMESTAMPTZ,
    
    closure_note TEXT,
    closed_by UUID REFERENCES users(id),
    closed_at TIMESTAMPTZ,
    
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

### notifications & delivery
```sql
CREATE TABLE notification_queue (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    alarm_id UUID REFERENCES alarms(id),
    channel VARCHAR(50) NOT NULL,             -- email, sms, telegram, in_app, ...
    recipient JSONB NOT NULL,                 -- {user_id, email, phone, telegram_id}
    template_id UUID,
    rendered_content TEXT,
    status VARCHAR(20) DEFAULT 'pending',     -- pending, sent, delivered, failed
    retry_count INTEGER DEFAULT 0,
    max_retries INTEGER DEFAULT 3,
    sent_at TIMESTAMPTZ,
    delivered_at TIMESTAMPTZ,
    error_message TEXT,
    metadata JSONB DEFAULT '{}'
);

CREATE TABLE user_notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id),
    alarm_id UUID REFERENCES alarms(id),
    title VARCHAR(500) NOT NULL,
    body TEXT,
    channel VARCHAR(50) DEFAULT 'in_app',
    is_read BOOLEAN DEFAULT FALSE,
    read_at TIMESTAMPTZ,
    is_cleared BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE notification_templates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    channel VARCHAR(50) NOT NULL,
    name VARCHAR(200) NOT NULL,
    subject_template TEXT,
    body_template TEXT,
    variables TEXT[],
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

### lock_screen
```sql
CREATE TABLE lock_screen_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    alarm_id UUID NOT NULL REFERENCES alarms(id),
    user_id UUID NOT NULL REFERENCES users(id),
    scope VARCHAR(20) NOT NULL,              -- full_system, module, page
    status VARCHAR(20) DEFAULT 'active',     -- active, completed, timed_out
    required_actions JSONB NOT NULL,
    completed_actions JSONB DEFAULT '{}',
    started_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    timeout_at TIMESTAMPTZ,
    metadata JSONB DEFAULT '{}'
);
```

### reminders
```sql
CREATE TABLE reminders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    alarm_id UUID REFERENCES alarms(id),
    title VARCHAR(500) NOT NULL,
    message TEXT,
    type VARCHAR(20) NOT NULL,               -- once, daily, weekly, monthly, cron
    cron_expression VARCHAR(100),
    start_at TIMESTAMPTZ,
    end_at TIMESTAMPTZ,
    last_fired_at TIMESTAMPTZ,
    next_fire_at TIMESTAMPTZ,
    is_active BOOLEAN DEFAULT TRUE,
    created_by UUID REFERENCES users(id),
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

## 15.2 ERD (Relationships)

```
tenants
   |
   +-- alarm_rules (N)
   |      |
   |      +-- workflow_templates (N)
   |      +-- checklist_templates (N)
   |
   +-- alarms (N)
   |      |
   |      +-- incidents (0..1)
   |      +-- workflow_instances (0..1)
   |      +-- checklist_instances (0..1)
   |      +-- capa (0..1)
   |      +-- lock_screen_sessions (0..N)
   |      +-- notification_queue (0..N)
   |      +-- user_notifications (0..N)
   |      +-- reminders (0..N)
   |
   +-- incidents (N)
   |      |
   |      +-- capa (0..N)
   |      +-- checklist_instances (0..N)
   |      +-- workflow_instances (0..N)
   |
   +-- capa (N)
   |
   +-- shift_schedules
   |
   +-- notification_templates
"""
)

# ════════════════════════════════════════════════
# 16. API DESIGN
# ════════════════════════════════════════════════
sec("16. API Design", """
## 16.1 Alarms API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/alarms/` | List alarms (paginated, filterable) |
| `GET` | `/api/alarms/{id}/` | Alarm detail |
| `PATCH` | `/api/alarms/{id}/` | Update alarm |
| `POST` | `/api/alarms/{id}/acknowledge/` | Acknowledge alarm |
| `POST` | `/api/alarms/{id}/assign/` | Assign to user |
| `POST` | `/api/alarms/{id}/resolve/` | Resolve alarm |
| `POST` | `/api/alarms/{id}/reopen/` | Reopen alarm |
| `POST` | `/api/alarms/{id}/shelve/` | Shelve alarm |
| `POST` | `/api/alarms/{id}/add_comment/` | Add comment |
| `GET` | `/api/alarms/{id}/history/` | Alarm history |
| `POST` | `/api/alarms/bulk-acknowledge/` | Bulk acknowledge |
| `GET` | `/api/alarms/stats/` | Alarm statistics |
| `GET` | `/api/alarms/summary/` | Live summary (severity breakdown) |

## 16.2 Rules API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/alarm-rules/` | List rules |
| `POST` | `/api/alarm-rules/` | Create rule |
| `GET` | `/api/alarm-rules/{id}/` | Rule detail |
| `PATCH` | `/api/alarm-rules/{id}/` | Update rule |
| `DELETE` | `/api/alarm-rules/{id}/` | Delete rule |
| `POST` | `/api/alarm-rules/{id}/toggle/` | Enable/disable rule |
| `POST` | `/api/alarm-rules/{id}/duplicate/` | Duplicate rule |
| `POST` | `/api/alarm-rules/{id}/test/` | Test rule against sample data |
| `POST` | `/api/alarm-rules/validate/` | Validate rule syntax |
| `GET` | `/api/alarm-rules/condition-types/` | List available condition types |
| `GET` | `/api/alarm-rules/trigger-types/` | List available trigger types |

## 16.3 Incidents API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/incidents/` | List incidents |
| `POST` | `/api/incidents/` | Create incident |
| `GET` | `/api/incidents/{id}/` | Incident detail |
| `PATCH` | `/api/incidents/{id}/` | Update incident |
| `POST` | `/api/incidents/{id}/assign/` | Assign |
| `POST` | `/api/incidents/{id}/start-investigation/` | Start investigation |
| `POST` | `/api/incidents/{id}/resolve/` | Resolve |
| `POST` | `/api/incidents/{id}/close/` | Close |
| `POST` | `/api/incidents/{id}/add-comment/` | Add comment |
| `POST` | `/api/incidents/{id}/attach-file/` | Attach file |
| `GET` | `/api/incidents/{id}/timeline/` | Incident timeline |
| `GET` | `/api/incidents/stats/` | Incident statistics |

## 16.4 Workflows API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/workflow-templates/` | List templates |
| `POST` | `/api/workflow-templates/` | Create template |
| `GET` | `/api/workflow-templates/{id}/` | Template detail |
| `PATCH` | `/api/workflow-templates/{id}/` | Update |
| `DELETE` | `/api/workflow-templates/{id}/` | Delete |
| `GET` | `/api/workflow-instances/` | List active instances |
| `GET` | `/api/workflow-instances/{id}/` | Instance detail |
| `POST` | `/api/workflow-instances/{id}/step-action/` | Execute step action |

## 16.5 Checklists API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/checklist-templates/` | List |
| `POST` | `/api/checklist-templates/` | Create |
| `GET` | `/api/checklist-templates/{id}/` | Detail |
| `PATCH` | `/api/checklist-templates/{id}/` | Update |
| `DELETE` | `/api/checklist-templates/{id}/` | Delete |
| `GET` | `/api/checklist-instances/` | List instances |
| `GET` | `/api/checklist-instances/{id}/` | Instance detail |
| `POST` | `/api/checklist-instances/{id}/submit/` | Submit checklist response |

## 16.6 CAPA API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/capa/` | List |
| `POST` | `/api/capa/` | Create |
| `GET` | `/api/capa/{id}/` | Detail |
| `PATCH` | `/api/capa/{id}/` | Update |
| `POST` | `/api/capa/{id}/add-action/` | Add action item |
| `POST` | `/api/capa/{id}/verify/` | Verify |
| `POST` | `/api/capa/{id}/approve/` | Approve |
| `POST` | `/api/capa/{id}/close/` | Close |
| `POST` | `/api/capa/{id}/rca/` | Submit RCA data |
| `GET` | `/api/capa/rca-methods/` | List RCA methods |

## 16.7 Notifications API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/notifications/` | List user notifications |
| `POST` | `/api/notifications/{id}/read/` | Mark as read |
| `POST` | `/api/notifications/mark-all-read/` | Mark all read |
| `GET` | `/api/notifications/templates/` | List templates |
| `POST` | `/api/notifications/templates/` | Create template |
| `GET` | `/api/notifications/channels/` | List available channels |
| `POST` | `/api/notifications/preferences/` | Update user preferences |

## 16.8 Lock Screen API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/lock-screen/active/` | Get active lock screen |
| `POST` | `/api/lock-screen/{id}/submit-action/` | Submit action |
| `POST` | `/api/lock-screen/{id}/complete/` | Complete lock screen |
| `GET` | `/api/lock-screen/{id}/status/` | Check status |

## 16.9 WebSocket Endpoints

| Endpoint | Description |
|----------|-------------|
| `ws://host/ws/live/alarms/` | Live alarm feed |
| `ws://host/ws/live/incidents/` | Live incident updates |
| `ws://host/ws/live/notifications/{user_id}/` | User notification stream |
| `ws://host/ws/live/lock-screen/{user_id}/` | Lock screen events |
| `ws://host/ws/live/alarm-stats/` | Real-time alarm statistics |
""")

# ════════════════════════════════════════════════
# 17. FRONTEND ARCHITECTURE
# ════════════════════════════════════════════════
sec("17. Frontend Architecture", """
## 17.1 Route Structure

```
src/app/
+-- (public)/
|   +-- login/
|
+-- factory/[id]/
|   +-- alarms/
|   |   +-- page.tsx                    # Alarm center (main)
|   |   +-- [alarmId]/
|   |   |   +-- page.tsx                # Alarm detail + workflow
|   |   |   +-- timeline/
|   |   |   |   +-- page.tsx            # Alarm timeline
|   |   |   +-- checklist/
|   |   |       +-- page.tsx            # Alarm checklist
|   |   +-- rules/
|   |   |   +-- page.tsx                # Rule list
|   |   |   +-- builder/
|   |   |   |   +-- page.tsx            # Rule builder (drag & drop)
|   |   |   +-- [ruleId]/
|   |   |       +-- page.tsx            # Rule detail
|   |   |   +-- templates/
|   |   |       +-- page.tsx            # Rule templates
|   |   +-- incidents/
|   |   |   +-- page.tsx                # Incident center
|   |   |   +-- [incidentId]/
|   |   |   |   +-- page.tsx            # Incident detail
|   |   |   |   +-- capa/
|   |   |   |   |   +-- page.tsx        # CAPA view
|   |   |   |   +-- rca/
|   |   |   |       +-- page.tsx        # Root cause analysis
|   |   |   +-- new/
|   |   |       +-- page.tsx            # Create incident
|   |   +-- capa/
|   |   |   +-- page.tsx                # CAPA list
|   |   |   +-- [capaId]/
|   |   |       +-- page.tsx            # CAPA detail
|   |   +-- workflows/
|   |   |   +-- page.tsx                # Workflow templates
|   |   |   +-- designer/
|   |   |   |   +-- page.tsx            # Workflow designer (graphical)
|   |   |   +-- [workflowId]/
|   |   |       +-- page.tsx            # Workflow detail
|   |   |   +-- instances/
|   |   |       +-- page.tsx            # Active instances
|   |   +-- notifications/
|   |   |   +-- page.tsx                # Notification center
|   |   |   +-- templates/
|   |   |   |   +-- page.tsx            # Notification templates
|   |   |   +-- channels/
|   |   |       +-- page.tsx            # Channel config
|   |   +-- checklists/
|   |   |   +-- page.tsx                # Checklist templates
|   |   |   +-- builder/
|   |   |       +-- page.tsx            # Checklist builder
|   |   +-- reminders/
|   |       +-- page.tsx                # Reminder list
|
+-- super-admin/
|   +-- alarms/
|   |   +-- page.tsx                    # Global alarm dashboard
|   |   +-- rules/
|   |   +-- analytics/
|   +-- notifications/
|       +-- settings/
|
+-- lock-screen/
    +-- page.tsx                        # Lock screen handler
```

## 17.2 Key Frontend Components

### Rule Builder (Drag & Drop)
```
+-- components/
    +-- alarms/
    |   +-- AlarmCenter.tsx              # Main alarm list + filters
    |   +-- AlarmCard.tsx                # Single alarm card
    |   +-- AlarmDetail.tsx              # Full alarm detail
    |   +-- AlarmTimeline.tsx            # Alarm event timeline
    |   +-- AlarmMap.tsx                 # Factory map with alarm markers
    |   +-- AlarmSeverityBadge.tsx       # Colored severity indicator
    |   +-- AlarmStatsBar.tsx            # Real-time stats bar
    +-- rules/
    |   +-- RuleBuilder.tsx              # Main rule builder container
    |   +-- ConditionCanvas.tsx          # Drag & drop canvas
    |   +-- ConditionNode.tsx            # Single condition node
    |   +-- GroupNode.tsx                # AND/OR/NOT group
    |   +-- SourceSelector.tsx           # Data source picker
    |   +-- TriggerTypePicker.tsx        # Trigger type selection
    |   +-- SeveritySelector.tsx         # Severity level picker
    |   +-- TargetConfig.tsx             # Notification target config
    |   +-- ScheduleConfig.tsx           # Schedule configuration
    |   +-- RuleTestPanel.tsx            # Test rule with sample data
    |   +-- RuleList.tsx                 # Rules table
    +-- incidents/
    |   +-- IncidentCenter.tsx           # Incident list + filters
    |   +-- IncidentDetail.tsx           # Full incident detail
    |   +-- IncidentForm.tsx             # Create/edit incident
    |   +-- IncidentTimeline.tsx         # Incident timeline
    |   +-- IncidentStats.tsx            # Statistics
    |   +-- FiveWhyDialog.tsx            # 5-Why RCA dialog
    |   +-- FishboneDiagram.tsx          # Fishbone RCA diagram
    +-- workflows/
    |   +-- WorkflowDesigner.tsx         # Graphical workflow designer
    |   +-- WorkflowStep.tsx             # Workflow step node
    |   +-- WorkflowInstanceView.tsx     # Active workflow tracking
    |   +-- ApprovalDialog.tsx           # Approve/reject dialog
    +-- notifications/
    |   +-- NotificationCenter.tsx       # User notifications
    |   +-- NotificationToast.tsx        # Toast notification component
    |   +-- NotificationPopup.tsx        # Popup notification
    |   +-- NotificationPreferences.tsx  # User notification settings
    +-- lock-screen/
    |   +-- LockScreenOverlay.tsx        # Full-screen lock overlay
    |   +-- SignaturePad.tsx             # Signature capture
    |   +-- QRScanner.tsx                # QR code scanner
    |   +-- PhotoCapture.tsx             # Camera/photo capture
    |   +-- ChecklistStep.tsx            # Checklist item component
    +-- checklists/
        +-- ChecklistBuilder.tsx         # Checklist template builder
        +-- ChecklistInstance.tsx        # Active checklist
        +-- ChecklistItem.tsx            # Individual checklist item
```
""")

# ════════════════════════════════════════════════
# 18. DASHBOARD & ANALYTICS
# ════════════════════════════════════════════════
sec("18. Dashboard & Analytics", """
## 18.1 Alarm Dashboard Widgets

| Widget | Type | Data Source |
|--------|------|-------------|
| **Alarm Summary** | Metric cards | Total, Open, Acknowledged, Resolved |
| **Severity Breakdown** | Donut/Pie | Alarms by severity |
| **Alarm Timeline** | Line chart | Alarms over time (last 24h/7d/30d) |
| **Top Factories** | Horizontal bar | Factories with most alarms |
| **Top Machines** | Horizontal bar | Machines with most alarms |
| **Top Tags** | Horizontal bar | Tags with most alarms |
| **Alarm Heatmap** | Calendar heatmap | Alarms by hour/day |
| **Critical Alarms** | Table | Live critical alarm list |
| **Open Incidents** | Table | Active incidents |
| **MTTR** | Metric + Sparkline | Mean Time To Resolve |
| **MTBF** | Metric + Sparkline | Mean Time Between Failures |
| **Response Time** | Line chart | Average response time trend |
| **Acknowledgement Rate** | Gauge | % acknowledged within SLA |
| **SLA Compliance** | Gauge | % alarms meeting SLA |
| **Downtime** | Area chart | Total downtime by day/week |
| **Escalation Funnel** | Funnel chart | Alarm flow through levels |
| **Category Breakdown** | Treemap | Alarms by category |
| **Live Alarm Feed** | Real-time list | Scrolling alarm list |
| **Alarm Map** | Map | Factory/machine locations with status |

## 18.2 Analytics Views

### Pivot Table
- Rows: Factory, Machine, Category, Severity, Status, User
- Columns: Time (hour/day/week/month), Severity
- Values: Count, Avg Duration, Total Downtime, Cost
- Filters: Date range, Factory, Severity, Category

### Trend Analysis
- Time-series aggregation
- Period-over-period comparison
- Forecasting (linear regression, moving average)
- Seasonality detection

### Root Cause Analysis
- Pareto charts by category/sub-category
- Fishbone diagram viewer
- 5-Why tree visualization
- Correlation matrix between tags and alarms

## 18.3 KPI Definitions

| KPI | Formula | Description |
|-----|---------|-------------|
| **MTTR** | Total Resolution Time / Resolved Alarms | Mean Time To Resolve |
| **MTBF** | Total Uptime / Number of Failures | Mean Time Between Failures |
| **Availability** | (Total Time - Downtime) / Total Time * 100 | System availability % |
| **FAR** | Total Alarms / Time Period | Alarm Frequency Rate |
| **AAR** | Acknowledged Alarms / Total Alarms * 100 | Alarm Acknowledgement Rate |
| **SAR** | Alarms within SLA / Total Alarms * 100 | SLA Achievement Rate |
| **EAR** | Escalated Alarms / Total Alarms * 100 | Escalation Rate |
| **Flapping Rate** | Flapping Alarms / Total Alarms * 100 | Alarm Storm Detection |
""")

# ════════════════════════════════════════════════
# 19-23. REMAINING SECTIONS (compact)
# ════════════════════════════════════════════════
sec("19-23. Remaining Architecture", """
## 19. Logs & Audit

Every event in Phase 3 is fully auditable:

| Log Type | Data | Retention |
|----------|------|-----------|
| **Alarm Log** | All alarm state changes, timestamps, users | 5 years |
| **Rule Log** | Rule creation, modification, enable/disable | 2 years |
| **Notification Log** | Every notification sent, channel, status, retries | 1 year |
| **Incident Log** | Full incident lifecycle with comments | 10 years |
| **Workflow Log** | Every workflow step, action, user, timestamp | 5 years |
| **Escalation Log** | All escalation events | 2 years |
| **Lock Screen Log** | Lock screen triggers, completions, timeouts | 2 years |
| **CAPA Log** | Full CAPA lifecycle | 10 years |
| **Audit Trail** | All admin actions on Phase 3 entities | 5 years |

### Audit-specific fields per entity:
- `created_by`, `created_at`
- `updated_by`, `updated_at`
- `version` (optimistic locking)
- `change_reason` (required for sensitive changes)

## 20. Permissions & Security

### Independent permissions (Phase 3):

| Permission | Scope | Description |
|------------|-------|-------------|
| `alarm.view` | Tenant | View alarms |
| `alarm.create` | Tenant | Create manual alarms |
| `alarm.edit` | Tenant | Edit alarm details |
| `alarm.delete` | Tenant | Delete/archive alarms |
| `alarm.acknowledge` | Factory | Acknowledge alarms |
| `alarm.resolve` | Factory | Resolve alarms |
| `alarm.assign` | Factory | Assign alarms |
| `alarm.manage_rules` | Tenant | CRUD alarm rules |
| `alarm.manage_templates` | Tenant | Manage alarm templates |
| `alarm.export` | Tenant | Export alarm data |
| `incident.view` | Tenant | View incidents |
| `incident.create` | Tenant | Create incidents |
| `incident.edit` | Tenant | Edit incidents |
| `incident.delete` | Tenant | Delete incidents |
| `incident.assign` | Factory | Assign incidents |
| `incident.resolve` | Factory | Resolve incidents |
| `incident.close` | Factory | Close incidents |
| `workflow.design` | Tenant | Design workflows |
| `workflow.manage` | Tenant | Manage workflow templates |
| `workflow.approve` | Factory | Approve workflow steps |
| `workflow.escalate` | Factory | Escalate workflow |
| `capa.view` | Tenant | View CAPA |
| `capa.create` | Tenant | Create CAPA |
| `capa.edit` | Tenant | Edit CAPA |
| `capa.approve` | Tenant | Approve CAPA |
| `capa.close` | Tenant | Close CAPA |
| `notification.manage` | Tenant | Manage notification templates |
| `notification.admin` | System | System-wide notification settings |
| `checklist.design` | Tenant | Design checklists |
| `checklist.complete` | Factory | Complete checklists |
| `report.alarm_analytics` | Tenant | View alarm analytics |
| `report.incident_analytics` | Tenant | View incident analytics |
| `lock_screen.bypass` | System | Bypass lock screen |

## 21. Templates

### Pre-built Alarm Rule Templates

| Template | Source | Condition | Severity | Incident |
|----------|--------|-----------|----------|----------|
| **Temperature High** | Tag | value > threshold for duration | Warning/Critical | Yes |
| **Temperature Low** | Tag | value < threshold for duration | Warning | Optional |
| **Pressure High** | Tag | value > threshold | Critical | Yes |
| **Machine Stop** | Tag/MQTT | value = 0 for duration | Critical | Yes |
| **Emergency Stop** | PLC/MQTT | value = 1 | Emergency | Yes |
| **Communication Lost** | PLC | last_seen > timeout | Critical | Yes |
| **Quality Deviation** | Tag/Form | value outside spec limits | Error | Yes |
| **Production Drop** | Tag/Chart | rate < threshold for duration | Warning | Optional |
| **Maintenance Due** | Tag/Schedule | counter > threshold | Notice | Optional |
| **Power Outage** | PLC/MQTT | multiple offline events | Emergency | Yes |
| **Security Breach** | System/API | multiple failed logins | Critical | Yes |
| **Data Gap** | Tag | no data for duration | Warning | Optional |
| **Anomaly Detected** | Tag/ML | anomaly score > threshold | Error | Yes |
| **Vibration High** | Tag | vibration > threshold | Warning/Critical | Yes |

### Pre-built Workflow Templates

| Template | Steps | Use Case |
|----------|-------|----------|
| **Operator Acknowledge** | Operator → Auto-close | Simple acknowledgment |
| **Supervisor Approval** | Operator → Supervisor → Close | Requires supervisor sign-off |
| **Maintenance Dispatch** | Operator → Maintenance → Supervisor → Close | Equipment repair workflow |
| **Quality Incident** | Operator → Quality → Manager → CAPA → Close | Quality issue management |
| **Emergency Response** | Operator → Supervisor → Manager → Director → CAPA | Emergency escalation |
| **CAPA Review** | RCA → Action Plan → Verification → Approval → Close | Full CAPA lifecycle |

### Pre-built Checklist Templates

| Template | Items | Use |
|----------|-------|-----|
| **Hot Work Permit** | 15 items (gas test, fire extinguisher, PPE...) | Maintenance safety |
| **Machine Startup** | 10 items (lubrication, guards, emergency stop...) | Pre-start check |
| **Shift Handover** | 8 items (production count, issues, notes...) | Shift change |
| **Incident Investigation** | 12 items (photos, witness, evidence...) | Incident response |
| **Lockout/Tagout** | 10 items (isolate, lock, test, tag...) | Maintenance safety |

## 22. UI/UX Design Language

### Design Inspirations
| Source | Elements |
|--------|----------|
| **Ignition** | Industrial dashboard layout, real-time data display |
| **Grafana** | Chart types, panel system, query builder |
| **Azure Monitor** | Alert rule builder, condition tree |
| **PagerDuty** | Incident management, escalation policies |
| **Linear** | Clean, fast, keyboard-first UX |
| **Notion** | Block-based content, easy editing |
| **Atlassian** | Workflow design, issue tracking |
| **Apple/Material Design 3** | Design system, motion, color tokens |

### Design Tokens
| Token | Value |
|-------|-------|
| **Font (UI)** | Vazirmatn (Persian), Inter (English) |
| **Font (Mono)** | JetBrains Mono |
| **Base Unit** | 4px |
| **Border Radius** | sm:6, md:8, lg:12, xl:16 |
| **Severity Colors** | See severity table above |
| **Glassmorphism** | For overlays and modals |
| **Animation** | 200ms ease-out, spring for drag |
| **RTL** | Full right-to-left, mirrored layouts |
| **Dark/Light** | Both modes fully supported |

### Lock Screen Design
```
+------------------------------------------+
|  🚨  هشدار بحرانی — اقدام فوری          |
|                                          |
|  دما: ۱۸۵°C  (حد مجاز: ۱۸۰°C)          |
|  کوره خط ۱ — کارخانه فولاد اهواز        |
|                                          |
|  📋 مراحل الزامی: ۴ باقی مانده          |
|  [1] شرح علت      [●●●●●●●●○○] 80%      |
|  [2] عکس از محل   [○○○○○○○○○○] 0%       |
|  [3] امضا         [○○○○○○○○○○] 0%       |
|  [4] تأیید سرپرست [○○○○○○○○○○] 0%       |
|                                          |
|  ⏱ زمان باقی: ۴:۳۲                      |
|                                          |
|  [ارسال و ادامه کار]                     |
+------------------------------------------+
```

## 23. Development Roadmap

### Phase 3.1 — Core Engine (Weeks 1-4)
- [ ] Database schema creation (alarms, rules, incidents)
- [ ] Alarm engine (create, update, acknowledge, resolve)
- [ ] REST API for alarms CRUD
- [ ] Basic alarm list page
- [ ] WebSocket alarm feed

### Phase 3.2 — Rule Builder (Weeks 5-8)
- [ ] Rule builder UI (drag & drop condition tree)
- [ ] Rule evaluation engine
- [ ] Condition types (comparison, range, duration, delta)
- [ ] REST API for rules
- [ ] Rule test/validate functionality

### Phase 3.3 — Notifications (Weeks 9-12)
- [ ] Notification dispatcher (in-app, email, SMS)
- [ ] Notification template system
- [ ] User notification preferences
- [ ] Multi-channel delivery
- [ ] Notification center page

### Phase 3.4 — Incident Management (Weeks 13-16)
- [ ] Incident CRUD + lifecycle
- [ ] Incident detail page
- [ ] Incident timeline
- [ ] File attachments
- [ ] Search and filtering

### Phase 3.5 — Workflow & Escalation (Weeks 17-20)
- [ ] Workflow designer (graphical)
- [ ] Workflow executor engine
- [ ] Escalation engine
- [ ] Shift awareness
- [ ] Lock screen workflow

### Phase 3.6 — CAPA & Checklists (Weeks 21-24)
- [ ] CAPA engine
- [ ] RCA (5-Why, Fishbone)
- [ ] Checklist templates
- [ ] Checklist instances
- [ ] Action plan management

### Phase 3.7 — Analytics & Dashboards (Weeks 25-28)
- [ ] Alarm dashboard widgets
- [ ] Pivot table analytics
- [ ] KPI calculations
- [ ] Export (PDF, Excel)
- [ ] Email reports

### Phase 3.8 — Polish & Scale (Weeks 29-32)
- [ ] Performance optimization
- [ ] Load testing (100K events/s)
- [ ] Documentation
- [ ] Deployment automation
- [ ] User training materials

---

> **Total estimated effort:** 32 weeks (8 months) with a team of 6-8 engineers.
> **Parallel tracks possible:** Backend (rule engine, alarm engine) and Frontend (rule builder, alarm dashboard) can run in parallel after Phase 3.1.
""")

# ════════════════════════════════════════════════
# WRITE
# ════════════════════════════════════════════════

def write_document():
    lines = []
    lines.append(sections[0]["body"])  # Cover + TOC
    lines.append("\n\n---\n\n")
    
    for i, s in enumerate(sections[1:], 1):
        lines.append(s["body"])
        lines.append("\n\n---\n\n")
    
    content = "".join(lines)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(content)
    
    print(f"Written {OUTPUT} ({len(content)} chars, {len(sections)} sections)")

if __name__ == "__main__":
    write_document()
