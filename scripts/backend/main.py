from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
import sys

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from models import (
    MetricsResponse,
    InsightsResponse,
    PersonasResponse,
    WarRoomStatusResponse,
    DataSummaryResponse,
    PredictionResponse,
)
from data.loader import load_sample_data, process_uploaded_file, _normalize_uploaded_df
from analytics.processor import DataProcessor

# Global data processor
processor = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load sample data on startup"""
    global processor
    processor = DataProcessor()
    # Load sample data
    df = load_sample_data()
    processor.load_data(df)
    print("[Backend] Sample data loaded on startup")
    yield
    print("[Backend] Shutting down")


app = FastAPI(
    title="Digital War Room API",
    description="Analytics and insights for digital wellbeing",
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "message": "Digital War Room API is running"}


@app.get("/data/summary", response_model=DataSummaryResponse)
async def get_data_summary():
    """Get overall data summary and statistics"""
    if not processor or not processor.data_loaded:
        return DataSummaryResponse(
            total_days=0,
            date_range="No data loaded",
            records_processed=0,
        )

    summary = processor.get_data_summary()
    return DataSummaryResponse(**summary)


@app.get("/metrics", response_model=MetricsResponse)
async def get_metrics():
    """Get computed metrics: focus, productivity, sleep, notifications, device dependency"""
    if not processor or not processor.data_loaded:
        return MetricsResponse(
            focus_score=0,
            productivity_score=0,
            sleep_quality_score=0,
            notification_load_score=0,
            device_dependency_score=0,
        )

    metrics = processor.compute_metrics()
    return MetricsResponse(**metrics)


@app.get("/data/timeseries")
async def get_timeseries():
    """Get time-series data for charts"""
    if not processor or not processor.data_loaded:
        return {"daily_data": []}

    timeseries = processor.get_timeseries_data()
    return timeseries


@app.get("/insights", response_model=InsightsResponse)
async def get_insights():
    """Get generated insights about digital wellbeing patterns"""
    if not processor or not processor.data_loaded:
        return InsightsResponse(
            insights=[],
            summary="No data available for analysis",
        )

    insights = processor.generate_insights()
    return InsightsResponse(**insights)


@app.get("/personas", response_model=PersonasResponse)
async def get_personas():
    """Get persona classification and scores"""
    if not processor or not processor.data_loaded:
        return PersonasResponse(
            top_personas=[],
            dominant_persona="Unknown",
        )

    personas = processor.classify_personas()
    return PersonasResponse(**personas)


@app.get("/warroom-status", response_model=WarRoomStatusResponse)
async def get_warroom_status():
    """Get overall war room status (thriving/overloaded/distracted/imbalanced)"""
    if not processor or not processor.data_loaded:
        return WarRoomStatusResponse(
            status="unknown",
            status_color="gray",
            overall_score=0,
            primary_threat="No data available",
        )

    status = processor.get_warroom_status()
    return WarRoomStatusResponse(**status)


@app.get("/predict/productivity", response_model=PredictionResponse)
async def predict_productivity():
    """Predict next day's productivity level based on current patterns"""
    if not processor or not processor.data_loaded:
        return PredictionResponse(error="No data available for prediction")

    prediction = processor.predict_productivity()
    if "error" in prediction:
        return PredictionResponse(error=prediction["error"])
    
    return PredictionResponse(
        predicted_productivity=prediction.get("predicted_productivity"),
        confidence=prediction.get("confidence")
    )


@app.post("/upload")
async def upload_csv(file: UploadFile = File(...)):
    """Upload and process a CSV file"""
    global processor
    try:
        df = await process_uploaded_file(file)
        processor.load_data(df)
        return {
            "status": "success",
            "message": f"Uploaded {len(df)} records",
            "records": len(df),
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal error processing upload")


def _infer_prediction_fields(df):
    import pandas as pd

    df = df.copy()
    df = _normalize_uploaded_df(df)

    if 'focus_time_minutes' not in df.columns and 'study_mins' in df.columns:
        df['focus_time_minutes'] = pd.to_numeric(df['study_mins'], errors='coerce')

    if 'device_usage_minutes' not in df.columns and 'device_hours_per_day' in df.columns:
        df['device_usage_minutes'] = (
            pd.to_numeric(df['device_hours_per_day'], errors='coerce') * 60
        ).round()

    sleep_hours = pd.to_numeric(df.get('sleep_hours', 0), errors='coerce').fillna(0)
    device_hours = pd.to_numeric(df.get('device_hours_per_day', 0), errors='coerce').fillna(0)
    study_mins = pd.to_numeric(df.get('study_mins', df.get('focus_time_minutes', 0)), errors='coerce').fillna(0)

    if 'notifications_count' not in df.columns:
        df['notifications_count'] = (
            25 + device_hours * 9 - study_mins / 15
        ).clip(lower=5, upper=140).round()

    if 'social_media_mins' not in df.columns:
        df['social_media_mins'] = (
            device_hours * 16 - sleep_hours * 4
        ).clip(lower=10, upper=220).round()

    if 'late_night_usage_minutes' not in df.columns:
        df['late_night_usage_minutes'] = (
            device_hours * 8 - sleep_hours * 3
        ).clip(lower=5, upper=140).round()

    if 'phone_unlocks' not in df.columns:
        df['phone_unlocks'] = (device_hours * 18 + study_mins / 10).clip(lower=15, upper=220).round()

    if 'productivity_level' not in df.columns:
        productivity = (study_mins / 240 * 70 + sleep_hours / 8 * 30)
        productivity = pd.Series(productivity).clip(0, 100)
        df['productivity_level'] = productivity.round()

    if 'app_switches_count' not in df.columns:
        df['app_switches_count'] = (40 + device_hours * 6 - study_mins / 20).clip(lower=10, upper=120).round()

    if 'longest_focus_session_minutes' not in df.columns:
        df['longest_focus_session_minutes'] = (study_mins * 0.35 + 15).clip(lower=10, upper=120).round()

    for col in [
        'device_usage_minutes',
        'notifications_count',
        'focus_time_minutes',
        'sleep_hours',
        'late_night_usage_minutes',
        'productivity_level',
        'app_switches_count',
        'longest_focus_session_minutes',
    ]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    return df


@app.post("/predict")
async def predict_wellbeing(data: dict):
    """Predict wellbeing metrics from input data"""
    try:
        import pandas as pd
        import numpy as np

        df = pd.DataFrame([data])
        df = _infer_prediction_fields(df)

        temp_processor = DataProcessor()
        temp_processor.load_data(df)

        metrics = temp_processor.compute_metrics()
        insights = temp_processor.generate_insights()
        personas = temp_processor.classify_personas()
        warroom_status = temp_processor.get_warroom_status()

        def convert_numpy_types(obj):
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, dict):
                return {k: convert_numpy_types(v) for k, v in obj.items()}
            elif isinstance(obj, (list, tuple)):
                return [convert_numpy_types(item) for item in obj]
            return obj

        return {
            "metrics": convert_numpy_types(metrics),
            "insights": convert_numpy_types(insights),
            "personas": convert_numpy_types(personas),
            "warRoomStatus": convert_numpy_types(warroom_status),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
