# Digital War Room - Architecture Guide

## System Overview

```
┌────────────────────────────────────────────────────────────────┐
│                     USER'S BROWSER                             │
│                   (http://localhost:3000)                      │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │           FRONTEND (Next.js 16 + React 19)              │ │
│  ├──────────────────────────────────────────────────────────┤ │
│  │                                                          │ │
│  │  app/page.tsx (Main Entry Point)                        │ │
│  │       ↓                                                  │ │
│  │  MainDashboard Component                                │ │
│  │       ├─→ API Client (lib/api.ts)                       │ │
│  │       │   └─→ Fetches from backend                      │ │
│  │       │                                                  │ │
│  │       ├─→ WarRoomStatusIndicator                        │ │
│  │       │   └─→ Shows overall status                      │ │
│  │       │                                                  │ │
│  │       ├─→ KPICards (5 Metrics)                          │ │
│  │       │   ├─→ Focus Score                               │ │
│  │       │   ├─→ Productivity                              │ │
│  │       │   ├─→ Sleep Quality                             │ │
│  │       │   ├─→ Notification Load                         │ │
│  │       │   └─→ Device Dependency                         │ │
│  │       │                                                  │ │
│  │       ├─→ TrendChart (Recharts)                         │ │
│  │       │   ├─→ Focus trends                              │ │
│  │       │   ├─→ Productivity trends                       │ │
│  │       │   └─→ Notifications vs Sleep                    │ │
│  │       │                                                  │ │
│  │       ├─→ PersonaCards (4 Archetypes)                   │ │
│  │       │   └─→ Behavioral classification                 │ │
│  │       │                                                  │ │
│  │       └─→ InsightPanel (AI Insights)                    │ │
│  │           └─→ Generated patterns                         │ │
│  │                                                          │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────────┐ │
│  │  Tailwind   │  │  shadcn/ui   │  │  Recharts Charts    │ │
│  │  CSS v4     │  │  Components  │  │  Visualizations     │ │
│  └─────────────┘  └──────────────┘  └──────────────────────┘ │
│                                                                │
└────────────────────────────────┬───────────────────────────────┘
                                 │
                    HTTP REST API (JSON)
                                 │
                    GET /metrics  │  GET /insights
                    GET /personas │  GET /data/timeseries
                    GET /warroom-status
                                 │
┌────────────────────────────────▼───────────────────────────────┐
│                     BACKEND (Python FastAPI)                   │
│                   (http://localhost:8000)                      │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │              FastAPI Application (main.py)              │ │
│  ├──────────────────────────────────────────────────────────┤ │
│  │                                                          │ │
│  │  Route Handlers:                                        │ │
│  │  GET /health          (Health check)                    │ │
│  │  GET /metrics         (Computed metrics)                │ │
│  │  GET /insights        (Generated insights)              │ │
│  │  GET /personas        (Persona classification)          │ │
│  │  GET /warroom-status  (Overall status)                  │ │
│  │  GET /data/summary    (Data statistics)                 │ │
│  │  GET /data/timeseries (30-day data for charts)          │ │
│  │  POST /upload         (CSV file upload)                 │ │
│  │                                                          │ │
│  └──────────────────────────────────────────────────────────┘ │
│                          ↓                                      │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │           DataProcessor (Analytics Engine)              │ │
│  ├──────────────────────────────────────────────────────────┤ │
│  │                                                          │ │
│  │  load_data(df)                                          │ │
│  │       └─→ Load and prepare time-series data             │ │
│  │                                                          │ │
│  │  compute_metrics()                                      │ │
│  │       ├─→ Focus Score                                   │ │
│  │       │   ├─→ avg_focus_time / 240 * 60                │ │
│  │       │   ├─→ avg_longest_session / 60 * 40            │ │
│  │       │   └─→ Clamp to 0-100                            │ │
│  │       │                                                  │ │
│  │       ├─→ Productivity Score                            │ │
│  │       │   ├─→ avg_productivity (0-100)                 │ │
│  │       │   ├─→ Subtract app_switch_penalty               │ │
│  │       │   └─→ Clamp to 0-100                            │ │
│  │       │                                                  │ │
│  │       ├─→ Sleep Quality Score                           │ │
│  │       │   ├─→ avg_sleep / 8 * 70                       │ │
│  │       │   ├─→ (1 - late_night / 120) * 30              │ │
│  │       │   └─→ Clamp to 0-100                            │ │
│  │       │                                                  │ │
│  │       ├─→ Notification Load Score                       │ │
│  │       │   └─→ (avg_notifications / 50) * 100            │ │
│  │       │                                                  │ │
│  │       └─→ Device Dependency Score                       │ │
│  │           └─→ (avg_device_hours / 12) * 100             │ │
│  │                                                          │ │
│  │  generate_insights()                                    │ │
│  │       ├─→ Compare high_notif vs low_notif focus times   │ │
│  │       ├─→ Analyze late_night_usage vs sleep_hours      │ │
│  │       ├─→ Trend device_usage over 7 days                │ │
│  │       ├─→ Calculate productivity variance               │ │
│  │       └─→ Count app_switches                            │ │
│  │                                                          │ │
│  │  classify_personas()                                    │ │
│  │       ├─→ Overloaded Multitasker Scoring                │ │
│  │       │   = (notif_load * 0.4 +                         │ │
│  │       │     (100-focus) * 0.3 +                         │ │
│  │       │      device_dep * 0.3)                          │ │
│  │       │                                                  │ │
│  │       ├─→ Night Owl Operator Scoring                    │ │
│  │       │   = ((100-sleep_quality) * 0.4 +                │ │
│  │       │      device_dep * 0.3 +                         │ │
│  │       │      late_night_hours * 0.3)                    │ │
│  │       │                                                  │ │
│  │       ├─→ Balanced Performer Scoring                    │ │
│  │       │   = (focus * 0.25 +                             │ │
│  │       │     productivity * 0.25 +                       │ │
│  │       │     sleep_quality * 0.25 +                      │ │
│  │       │     (100-notif_load) * 0.25)                    │ │
│  │       │                                                  │ │
│  │       └─→ Deep Work Specialist Scoring                  │ │
│  │           = (focus * 0.4 +                              │ │
│  │              longest_session * 0.3 +                    │ │
│  │              (100-notif_load) * 0.3)                    │ │
│  │                                                          │ │
│  │  get_warroom_status()                                   │ │
│  │       ├─→ Overall Score = (focus * 0.25 +               │ │
│  │       │                     productivity * 0.25 +        │ │
│  │       │                     sleep_quality * 0.25 +       │ │
│  │       │                     (100-notif_load) * 0.25)    │ │
│  │       │                                                  │ │
│  │       ├─→ >= 75 → THRIVING (Green)                      │ │
│  │       ├─→ >= 60 → BALANCED (Blue)                       │ │
│  │       ├─→ >= 45 → DISTRACTED (Yellow)                   │ │
│  │       └─→ < 45  → OVERLOADED (Red)                      │ │
│  │                                                          │ │
│  └──────────────────────────────────────────────────────────┘ │
│                          ↓                                      │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │              Data Layer (Data Processing)               │ │
│  ├──────────────────────────────────────────────────────────┤ │
│  │                                                          │ │
│  │  CSV Loader (data/loader.py)                            │ │
│  │       ├─→ load_sample_data()                            │ │
│  │       │   ├─→ Load from file OR                          │ │
│  │       │   └─→ generate_sample_data(days=60)             │ │
│  │       │                                                  │ │
│  │       └─→ process_uploaded_file(file)                   │ │
│  │           ├─→ Parse CSV                                 │ │
│  │           ├─→ Validate columns                          │ │
│  │           └─→ Return DataFrame                           │ │
│  │                                                          │ │
│  │  Sample Data Generation                                 │ │
│  │       ├─→ 60 days of synthetic data                     │ │
│  │       ├─→ Realistic patterns with correlations          │ │
│  │       ├─→ Weekday vs weekend variations                 │ │
│  │       └─→ Saved to sample_data.csv                      │ │
│  │                                                          │ │
│  │  Data Processing                                        │ │
│  │       ├─→ Parse date columns                            │ │
│  │       ├─→ Handle missing values                         │ │
│  │       ├─→ Normalize numeric values                      │ │
│  │       └─→ Calculate derived metrics                     │ │
│  │                                                          │ │
│  └──────────────────────────────────────────────────────────┘ │
│                          ↓                                      │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │              Data Storage (In-Memory)                   │ │
│  ├──────────────────────────────────────────────────────────┤ │
│  │                                                          │ │
│  │  Pandas DataFrame                                       │ │
│  │  ┌────────────────────────────────────────────────────┐ │ │
│  │  │ date │ device_usage │ notifications │ focus_time  │ │ │
│  │  │      │   (minutes)  │   (count)     │ (minutes)   │ │ │
│  │  ├──────┼──────────────┼───────────────┼─────────────┤ │ │
│  │  │ ...  │      360     │      42       │    180      │ │ │
│  │  │ ...  │      420     │      55       │    120      │ │ │
│  │  │ ...  │      300     │      38       │    240      │ │ │
│  │  └────────────────────────────────────────────────────┘ │ │
│  │                                                          │ │
│  │  (60 rows × 9 columns = 540 data points)                │ │
│  │                                                          │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

## Data Flow Sequence

### 1. Application Startup

```
Backend:
  1. FastAPI app initializes
  2. DataProcessor created
  3. Sample data loaded (60 days)
  4. Data added to DataFrame
  5. Server ready on :8000

Frontend:
  1. Next.js app initializes
  2. MainDashboard component mounts
  3. useEffect hook triggers
  4. Parallel API calls initiated
```

### 2. Data Request Flow

```
Frontend Request:
  await apiClient.getMetrics()
  
API Client:
  fetch('http://localhost:8000/metrics')
  
Backend:
  GET /metrics endpoint
  → processor.compute_metrics()
  → Calculate focus, productivity, sleep, notifications, device scores
  → Return MetricsResponse JSON
  
Frontend Response:
  Update state with metrics
  Render KPI Cards
  Display trend indicators
```

### 3. Insights Generation Flow

```
Raw Data (60 days):
  ┌──────────────────────────────┐
  │ device_usage, notifications  │
  │ focus_time, sleep_hours      │
  │ productivity_level           │
  └──────────────────────────────┘
           ↓
     Data Processor
           ↓
  ┌──────────────────────────────┐
  │ Compare high vs low notif days│
  │ Analyze sleep vs late night  │
  │ Check device trend           │
  │ Calculate productivity var   │
  │ Count app switches           │
  └──────────────────────────────┘
           ↓
     Generate 5+ Insights
           ↓
  ┌──────────────────────────────┐
  │ Each with:                   │
  │ - Title & description        │
  │ - Confidence score (0-100)   │
  │ - Supporting metric          │
  │ - Visual icon                │
  └──────────────────────────────┘
           ↓
  Display in InsightPanel
```

### 4. Persona Classification Flow

```
Computed Metrics:
  ├─ focus_score: 72.5
  ├─ productivity_score: 68.3
  ├─ sleep_quality_score: 65.0
  ├─ notification_load_score: 78.2
  └─ device_dependency_score: 82.1
           ↓
  Calculate Persona Scores:
  
  Overloaded Multitasker:
    = (78.2 * 0.4) + (100-72.5 * 0.3) + (82.1 * 0.3)
    = 31.28 + 8.25 + 24.63 = 64.16%
  
  Night Owl Operator:
    = (100-65 * 0.4) + (82.1 * 0.3) + (60 * 0.3)
    = 14 + 24.63 + 18 = 56.63%
  
  Balanced Performer:
    = (72.5 * 0.25) + (68.3 * 0.25) + (65 * 0.25) + (21.8 * 0.25)
    = 18.125 + 17.075 + 16.25 + 5.45 = 56.9%
  
  Deep Work Specialist:
    = (72.5 * 0.4) + (45 * 0.3) + (21.8 * 0.3)
    = 29 + 13.5 + 6.54 = 49.04%
           ↓
  Top 3 Personas (by score):
    1. Overloaded Multitasker - 64.16%
    2. Night Owl Operator - 56.63%
    3. Balanced Performer - 56.9%
           ↓
  Display PersonaCards
```

### 5. War Room Status Determination

```
Overall Score:
  = (focus * 0.25) + 
    (productivity * 0.25) + 
    (sleep_quality * 0.25) + 
    ((100-notification_load) * 0.25)
           ↓
  Score: 68.5
           ↓
  Status Decision Logic:
  
  if score >= 75:
    status = "THRIVING" (Green)
    threat = "None - Digital wellbeing is healthy"
  elif score >= 60:
    status = "BALANCED" (Blue)
    threat = "Minor optimization opportunities"
  elif score >= 45:
    status = "DISTRACTED" (Yellow)
    if notification_load > 70:
      threat = "High notification load fragmenting focus"
  else:
    status = "OVERLOADED" (Red)
    if notification_load > 80:
      threat = "Critical notification overload"
           ↓
  Display WarRoomStatusIndicator
```

## Component Hierarchy

```
MainDashboard (Client Component)
├── Header
├── WarRoomStatusIndicator (status: WarRoomStatus)
├── KPICards (metrics: Metrics)
│   ├── KPICard (focus_score)
│   ├── KPICard (productivity_score)
│   ├── KPICard (sleep_quality_score)
│   ├── KPICard (notification_load_score)
│   └── KPICard (device_dependency_score)
├── TrendChart (data: DailyData[])
│   ├── LineChart (focus trends)
│   ├── BarChart (productivity)
│   └── LineChart (notifications vs sleep)
├── PersonaCards (personas: PersonasResponse)
│   ├── PersonaCard (Overloaded Multitasker)
│   ├── PersonaCard (Night Owl Operator)
│   └── PersonaCard (Balanced Performer)
└── InsightPanel (insights: InsightsResponse)
    ├── InsightCard (correlation insights)
    ├── InsightCard (pattern insights)
    └── InsightCard (trend insights)
```

## Type Flow

```
Backend Models (Pydantic):
  MetricsResponse → JSON
  InsightsResponse → JSON
  PersonasResponse → JSON
  WarRoomStatusResponse → JSON
           ↓
  HTTP (over network)
           ↓
Frontend Types (TypeScript):
  Metrics
  Insight[]
  PersonaScore[]
  WarRoomStatus
           ↓
  Component Props
           ↓
  React Rendering
```

## State Management

```
MainDashboard Component State:

const [loading, setLoading] = useState(true)
const [error, setError] = useState(null)
const [metrics, setMetrics] = useState(null)
const [insights, setInsights] = useState(null)
const [personas, setPersonas] = useState(null)
const [warRoomStatus, setWarRoomStatus] = useState(null)
const [timeSeries, setTimeSeries] = useState(null)

useEffect(() => {
  // On mount, fetch all data in parallel
  Promise.all([
    apiClient.getMetrics(),
    apiClient.getInsights(),
    apiClient.getPersonas(),
    apiClient.getWarRoomStatus(),
    apiClient.getTimeSeries()
  ])
  .then(([m, i, p, s, t]) => {
    setMetrics(m)
    setInsights(i)
    setPersonas(p)
    setWarRoomStatus(s)
    setTimeSeries(t)
    setLoading(false)
  })
  .catch(err => {
    setError(err.message)
    setLoading(false)
  })
}, [])
```

## Performance Optimization

### Frontend
- Parallel data fetching (Promise.all)
- Memoized components (React.memo)
- Lazy loading charts (Recharts virtualization)
- CSS-based animations (GPU accelerated)

### Backend
- In-memory caching (after first computation)
- Vectorized operations (NumPy/Pandas)
- Async endpoints (FastAPI)
- No database I/O for MVP

## Scalability Path

```
Current (MVP):
  Frontend → FastAPI (localhost) → In-Memory Data
  
Phase 2 (Database):
  Frontend → FastAPI → PostgreSQL
  + Add SQLAlchemy models
  + Add user authentication
  + Persist historical data

Phase 3 (Distributed):
  Frontend → API Gateway → Multiple FastAPI instances
  + Load balancing
  + Horizontal scaling
  + Cache layer (Redis)

Phase 4 (Real-time):
  Frontend ← WebSocket → FastAPI ← Real device APIs
  + Apple Health integration
  + Google Fit integration
  + Live metric updates
```

---

This architecture is designed to be:
- **Simple** for initial development
- **Clear** for code understanding
- **Scalable** for production growth
- **Maintainable** for long-term support
