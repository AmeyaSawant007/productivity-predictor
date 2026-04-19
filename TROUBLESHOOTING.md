# Digital War Room - Troubleshooting Guide

Common issues and solutions for getting the app running.

## Backend Issues

### 1. Backend Won't Start

**Error:**
```
command not found: bash
or
python: command not found
```

**Solution:**
- Ensure you're in the `scripts` directory
- Use `python3` instead of `python` if needed
- Make sure Python 3.9+ is installed:
  ```bash
  python3 --version
  ```

---

### 2. Module Not Found Error

**Error:**
```
ModuleNotFoundError: No module named 'fastapi'
ModuleNotFoundError: No module named 'pandas'
```

**Solution:**
Install dependencies manually:
```bash
pip install fastapi uvicorn pandas numpy python-multipart

# Or if pip3:
pip3 install fastapi uvicorn pandas numpy python-multipart
```

---

### 3. Port Already in Use

**Error:**
```
Address already in use: ('0.0.0.0', 8000)
```

**Solution:**
Kill the process using port 8000:

**macOS/Linux:**
```bash
lsof -ti:8000 | xargs kill -9

# Or find the process:
lsof -i :8000
kill -9 <PID>
```

**Windows:**
```bash
# Find process:
netstat -ano | findstr :8000

# Kill it:
taskkill /PID <PID> /F
```

---

### 4. CORS Error in Console

**Error:**
```
Access to XMLHttpRequest at 'http://localhost:8000/metrics' from origin 
'http://localhost:3000' has been blocked by CORS policy
```

**Solution:**
- Verify backend is using CORS middleware (check `main.py`)
- Try accessing backend directly: `curl http://localhost:8000/health`
- Restart backend server
- Check that both are on correct ports (3000 for frontend, 8000 for backend)

---

### 5. Backend Returns Empty Data

**Error:**
```
{"insights": [], "summary": ""}
or
{"focus_score": 0, ...}
```

**Solution:**
- Check that data was loaded on startup
- Verify the backend log shows "Sample data loaded"
- Try restarting the backend - it generates data fresh each time
- Ensure synthetic data generation is not skipped

---

### 6. Python Virtual Environment Issues

**Error:**
```
No module named venv
or
Cannot find activate script
```

**Solution:**
Create virtual environment manually:
```bash
python3 -m venv venv

# Activate:
# macOS/Linux:
source venv/bin/activate

# Windows:
venv\Scripts\activate

# Install dependencies:
pip install fastapi uvicorn pandas numpy python-multipart
```

---

## Frontend Issues

### 1. Connection Error on Dashboard

**Error:**
```
Failed to load data from backend. Make sure the API server is running 
on http://localhost:8000
```

**Solution:**

1. **Check backend is running:**
   ```bash
   curl http://localhost:8000/health
   # Should return: {"status":"ok","message":"..."}
   ```

2. **Verify backend is on correct port:**
   - Should be `http://localhost:8000`
   - Check `lib/api.ts` for correct URL

3. **Check environment variable:**
   - Create `.env.local` file in project root:
     ```
     NEXT_PUBLIC_API_URL=http://localhost:8000
     ```

4. **Browser DevTools debugging:**
   - Open DevTools (F12)
   - Check Network tab
   - Look for failed requests
   - Check Console for errors

---

### 2. Charts Not Rendering

**Error:**
```
Charts appear blank or undefined errors
```

**Solution:**

1. **Install Recharts:**
   ```bash
   npm install recharts
   # or
   pnpm add recharts
   ```

2. **Check data is being fetched:**
   - Open DevTools Console
   - Look for data in Network tab
   - Verify `/data/timeseries` endpoint returns data

3. **Clear Next.js cache:**
   ```bash
   rm -rf .next
   npm run dev
   ```

---

### 3. TypeScript Errors

**Error:**
```
Type 'Metrics' is not assignable to type...
or
Property 'xyz' does not exist on type
```

**Solution:**

1. **Update types in `lib/types.ts`** to match backend response
2. **Restart dev server** after type changes
3. **Check backend API response** matches expected types

---

### 4. Components Not Loading

**Error:**
```
Cannot find module '@/components/...'
or
White/blank page
```

**Solution:**

1. **Check file paths are correct:**
   - All paths should use `@/` prefix
   - Verify files exist in `components/` directory

2. **Rebuild Next.js:**
   ```bash
   npm run dev
   ```

3. **Clear cache:**
   ```bash
   rm -rf .next node_modules
   npm install
   npm run dev
   ```

---

### 5. Styling Issues

**Error:**
```
Components appear unstyled
or
Colors are wrong
```

**Solution:**

1. **Verify Tailwind CSS is working:**
   - Check `app/globals.css` imports Tailwind
   - Verify `tailwind.config.ts` exists

2. **Clear Tailwind cache:**
   ```bash
   rm -rf .next
   npm run dev
   ```

3. **Check dark mode:**
   - Ensure body has dark mode classes
   - Verify CSS custom properties are set

---

## Common Setup Mistakes

### Mistake 1: Running Both Servers on Wrong Ports

**Problem:** Can't connect between frontend and backend

**Fix:**
- Frontend should be on `http://localhost:3000`
- Backend should be on `http://localhost:8000`
- Use different terminal windows for each

---

### Mistake 2: Not Installing Dependencies

**Problem:** Module not found errors

**Fix:**
```bash
# Frontend dependencies:
npm install

# Backend dependencies:
pip install fastapi uvicorn pandas numpy python-multipart
```

---

### Mistake 3: Running Backend from Wrong Directory

**Problem:** Can't find Python files

**Fix:**
```bash
cd scripts
bash run_backend.sh
# NOT: cd scripts/backend && python main.py
```

---

### Mistake 4: Forgetting Environment Variables

**Problem:** Backend URL is wrong

**Fix:**
Create `.env.local`:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## Data Issues

### 1. No Data Displayed

**Problem:** Dashboard shows loading forever or empty

**Solution:**

1. **Check backend generated data:**
   ```bash
   # In backend terminal, should see:
   [Backend] Sample data loaded on startup
   ```

2. **Verify API endpoints return data:**
   ```bash
   curl http://localhost:8000/metrics
   curl http://localhost:8000/data/timeseries
   ```

3. **Check backend logs** for errors

---

### 2. Uploading CSV Fails

**Problem:** Upload endpoint returns error

**Solution:**

1. **Verify CSV format:**
   - Required columns: date, device_usage_minutes, notifications_count, focus_time_minutes, sleep_hours
   - Date format: YYYY-MM-DD
   - All numbers must be valid

2. **Upload correctly:**
   ```bash
   curl -X POST -F "file=@data.csv" http://localhost:8000/upload
   ```

3. **Check response:**
   ```json
   {
     "status": "success",
     "message": "Uploaded 60 records",
     "records": 60
   }
   ```

---

### 3. Wrong Metrics Values

**Problem:** Scores seem incorrect

**Solution:**

1. **Metrics are computed from random data:**
   - Scores are based on algorithms in `processor.py`
   - Different runs produce different values (new synthetic data)

2. **To test with known data:**
   - Upload custom CSV with specific values
   - Check calculations in backend code

3. **Verify algorithm:**
   - Read `scripts/backend/analytics/processor.py`
   - Check metric calculation formulas

---

## Performance Issues

### 1. Dashboard Loads Slowly

**Problem:** Takes >5 seconds to load

**Solution:**

1. **Check network speed:**
   ```bash
   # Backend should respond instantly:
   time curl http://localhost:8000/metrics
   ```

2. **Check for browser extensions:**
   - Disable extensions that might interfere
   - Try in incognito mode

3. **Rebuild frontend:**
   ```bash
   npm run build
   npm start
   ```

---

### 2. Charts Animate Slowly

**Problem:** Charts are janky or delayed

**Solution:**

1. **Disable animations temporarily:**
   - Edit `components/charts/trend-chart.tsx`
   - Set `isAnimationActive={false}` on chart elements

2. **Reduce data points:**
   - Charts show 30-day data (last 30 records)
   - Reduce further if needed

3. **Check hardware:**
   - Close other applications
   - Check CPU/memory usage

---

## Debugging Techniques

### 1. Enable Console Logging

Add debug statements to `components/dashboard/main-dashboard.tsx`:

```typescript
useEffect(() => {
  console.log("[DEBUG] Loading data...");
  apiClient.getMetrics()
    .then(data => {
      console.log("[DEBUG] Metrics loaded:", data);
      setMetrics(data);
    })
    .catch(error => {
      console.error("[DEBUG] Metrics error:", error);
      setError(error.message);
    });
}, []);
```

---

### 2. Check Backend Logs

The backend prints to console. Look for:
```
[Backend] Sample data loaded on startup
[Processor] Loaded 60 records
[API] GET /metrics
```

---

### 3. Use Browser DevTools

**Network Tab:**
- Check HTTP requests/responses
- Look for 200 vs error status codes
- Verify response data is correct

**Console Tab:**
- Look for JavaScript errors
- Check API call logs
- See warning messages

**Application Tab:**
- Check localStorage/sessionStorage
- Verify environment variables in build

---

### 4. API Documentation

While backend is running, visit: **http://localhost:8000/docs**

This gives you:
- All available endpoints
- Expected request/response formats
- Ability to test endpoints directly
- Automatic documentation

---

## Still Stuck?

1. **Re-read QUICKSTART.md** - Most issues are in the setup
2. **Check SETUP.md** - Detailed configuration guide
3. **Review ARCHITECTURE.md** - Understand the system
4. **Check logs** - Both browser console and backend terminal
5. **Try fresh install:**
   ```bash
   rm -rf node_modules .next
   npm install
   npm run dev
   ```

---

## Report Issues

When reporting issues, include:
1. Error message (exact text)
2. What you were trying to do
3. Which terminal (frontend or backend)
4. Operating system
5. Node.js version (`node --version`)
6. Python version (`python3 --version`)

---

**Happy debugging! You've got this.**
