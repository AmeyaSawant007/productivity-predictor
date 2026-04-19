# Digital War Room - Setup & Running Guide

This is a full-stack digital wellbeing analytics platform with a Python FastAPI backend and Next.js frontend.

## Quick Start

### 1. Start the Backend

The backend needs to run on port 8000. Open a terminal and run:

```bash
cd scripts
bash run_backend.sh
```

This will:
- Install Python dependencies (fastapi, uvicorn, pandas, numpy)
- Generate synthetic sample data (60 days of digital activity)
- Start the FastAPI server on `http://localhost:8000`

You should see output like:
```
Starting Digital War Room backend...
API will be available at http://localhost:8000
API docs at http://localhost:8000/docs
```

#### Verify Backend is Running

Open your browser to `http://localhost:8000/docs` to see the interactive API documentation.

### 2. Start the Frontend

In a **new terminal** (keep the backend running), start the Next.js development server:

```bash
npm run dev
# or
pnpm dev
```

The frontend will be available at `http://localhost:3000`

### 3. View the Dashboard

Open `http://localhost:3000` in your browser. You should see:
- War Room Status indicator
- KPI cards (Focus, Productivity, Sleep, Notifications, Device Dependency)
- Trend charts showing 30-day patterns
- Digital personas matching your behavior
- AI-generated insights

## Architecture

### Backend (Python FastAPI)

Located in `/scripts/backend/`

**Key Components:**
- `main.py` - FastAPI application and endpoints
- `models.py` - Pydantic request/response schemas
- `data/loader.py` - CSV loading and synthetic data generation
- `analytics/processor.py` - Core analytics engine with metrics, insights, and persona classification

**API Endpoints:**
- `GET /health` - Health check
- `GET /metrics` - Computed metrics (focus, productivity, sleep, notifications, device dependency)
- `GET /insights` - Generated insights and patterns
- `GET /personas` - Digital persona classification
- `GET /warroom-status` - Overall status (thriving/balanced/distracted/overloaded)
- `GET /data/summary` - Data statistics
- `GET /data/timeseries` - Time-series data for charts
- `POST /upload` - Upload custom CSV file

### Frontend (Next.js + React)

**Pages:**
- `app/page.tsx` - Main dashboard

**Components:**
- `components/dashboard/` - Main layout and header
- `components/warroom/` - Status indicator and KPI cards
- `components/charts/` - Trend visualizations
- `components/personas/` - Persona cards
- `components/insights/` - Insight panels

**Utilities:**
- `lib/api.ts` - API client for backend communication
- `lib/types.ts` - TypeScript interfaces for API responses

## Data

The system uses **synthetic sample data** by default:
- 60 days of digital activity
- Realistic patterns with correlations
- Device usage, notifications, focus time, sleep quality, productivity

### Using Custom Data

To upload your own CSV data:

1. Prepare a CSV with columns:
   - `date` (YYYY-MM-DD format)
   - `device_usage_minutes`
   - `notifications_count`
   - `focus_time_minutes`
   - `sleep_hours`
   - Optional: `late_night_usage_minutes`, `app_switches_count`, `longest_focus_session_minutes`, `productivity_level`

2. Use the `/upload` endpoint:
   ```bash
   curl -X POST -F "file=@your_data.csv" http://localhost:8000/upload
   ```

## Analytics Engine

### Metrics Computed

1. **Focus Score** (0-100)
   - Based on daily focus time and longest focus session
   - Higher = better focus and fewer interruptions

2. **Productivity Score** (0-100)
   - Based on reported productivity and app switching frequency
   - Higher = more productive work

3. **Sleep Quality Score** (0-100)
   - Based on sleep hours and late-night device usage
   - Higher = better sleep

4. **Notification Load Score** (0-100)
   - Based on notification frequency
   - Higher = more notifications (potential distraction)

5. **Device Dependency Score** (0-100)
   - Based on total daily device usage
   - Higher = more device-dependent

### Digital Personas

The system classifies users into four archetypes:

1. **Overloaded Multitasker**
   - High notifications, fragmented focus, high device dependency
   - Risk: attention fragmentation and burnout

2. **Night Owl Operator**
   - Late-night usage, irregular sleep, off-hours productivity
   - Risk: sleep disruption affecting daily performance

3. **Balanced Performer**
   - Consistent focus, moderate notifications, healthy sleep
   - Status: healthy digital wellbeing

4. **Deep Work Specialist**
   - Long focus sessions, rare interruptions, low notifications
   - Status: excellent focus and concentration

### Insights Generated

The system analyzes correlations and patterns:
- Focus vs notification impact
- Sleep quality vs late-night usage
- Device dependency trends
- Productivity variations
- App switching frequency

## Troubleshooting

### Backend won't start

**Error: `ModuleNotFoundError: No module named 'fastapi'`**
- Install dependencies manually:
  ```bash
  pip install fastapi uvicorn pandas numpy python-multipart
  ```

**Error: `Address already in use`**
- Port 8000 is in use. Kill the process:
  ```bash
  # On macOS/Linux:
  lsof -ti:8000 | xargs kill -9
  
  # On Windows:
  netstat -ano | findstr :8000
  taskkill /PID <PID> /F
  ```

### Frontend can't connect to backend

**Error message: "Failed to load data from backend"**
- Make sure backend is running on `http://localhost:8000`
- Check network tab in browser DevTools for CORS errors
- Verify backend is accessible: `curl http://localhost:8000/health`

### Charts not showing

- Ensure Recharts is installed: `npm install recharts`
- Check browser console for errors
- Wait for data to load (it should take < 2 seconds)

## Development Notes

### Backend Development

The FastAPI app uses:
- **Uvicorn** - ASGI server
- **Pydantic** - Data validation
- **Pandas** - Data processing
- **NumPy** - Numerical computations

To modify analytics:
1. Edit `scripts/backend/analytics/processor.py`
2. Add new metrics in `compute_metrics()`
3. Add new insights in `generate_insights()`
4. Update response models in `models.py`

### Frontend Development

The frontend uses:
- **React 19** - UI framework
- **shadcn/ui** - Component library
- **Tailwind CSS** - Styling
- **Recharts** - Data visualization
- **Lucide Icons** - Icon library

To add new charts or features:
1. Create new component in `components/`
2. Use `apiClient` to fetch data from backend
3. Add types to `lib/types.ts`

## Deployment

### Deploy Frontend to Vercel

```bash
vercel
```

### Deploy Backend

Options:
1. **Railway** - Python FastAPI friendly
2. **Fly.io** - Good for Python apps
3. **Render** - Simple deployment
4. **AWS Lambda** with API Gateway

Set `NEXT_PUBLIC_API_URL` environment variable to your backend URL.

## Performance Optimization

- Backend caches computed metrics
- Frontend fetches all data in parallel
- Charts virtualize large datasets (Recharts optimization)
- Synthetic data generation is instant

## Future Enhancements

- Database integration (PostgreSQL) for data persistence
- User authentication and multi-user support
- Real-time data updates via WebSocket
- ML-based anomaly detection
- Mobile app version
- Integration with device APIs (Apple Health, Google Fit)
- Custom alerts and notifications
- Data export (PDF reports)

## License

This project is part of a hackathon demo. Feel free to fork, modify, and build upon it.
