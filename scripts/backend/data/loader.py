import pandas as pd
import numpy as np
from pathlib import Path
from fastapi import UploadFile
import io
from datetime import datetime, timedelta


def generate_sample_data(days: int = 60) -> pd.DataFrame:
    """Generate realistic sample data for digital wellbeing metrics"""
    np.random.seed(42)
    
    data = []
    start_date = datetime.now() - timedelta(days=days)
    
    for i in range(days):
        date = start_date + timedelta(days=i)
        
        # Weekday vs weekend patterns
        is_weekend = date.weekday() >= 5
        
        # Generate correlated metrics
        device_hours = np.random.normal(6 if not is_weekend else 8, 2)
        device_hours = np.clip(device_hours, 1, 14)
        
        notifications_count = np.random.normal(45 if not is_weekend else 35, 15)
        notifications_count = max(0, int(notifications_count))
        
        # More notifications = less focus
        focus_minutes = np.random.normal(180 if notifications_count < 40 else 120, 40)
        focus_minutes = max(0, int(focus_minutes))
        
        # Late night usage impacts sleep
        late_night_minutes = np.random.normal(60 if is_weekend else 30, 20)
        late_night_minutes = max(0, int(late_night_minutes))
        
        sleep_hours = np.random.normal(7 if late_night_minutes < 60 else 5.5, 1)
        sleep_hours = np.clip(sleep_hours, 3, 9)
        
        # Productivity correlates with focus and sleep
        productivity_level = (focus_minutes / 240 * 50 + sleep_hours / 8 * 50) + np.random.normal(0, 5)
        productivity_level = np.clip(productivity_level, 0, 100)
        
        data.append({
            'date': date.strftime('%Y-%m-%d'),
            'device_usage_minutes': int(device_hours * 60),
            'notifications_count': notifications_count,
            'focus_time_minutes': focus_minutes,
            'sleep_hours': round(sleep_hours, 1),
            'late_night_usage_minutes': late_night_minutes,
            'productivity_level': round(productivity_level, 1),
            'app_switches_count': int(np.random.normal(40 if focus_minutes > 150 else 60, 10)),
            'longest_focus_session_minutes': int(np.random.normal(45 if focus_minutes > 150 else 20, 15)),
        })
    
    return pd.DataFrame(data)


def load_sample_data() -> pd.DataFrame:
    """Load sample data from CSV or generate if not available"""
    # Try to load from the new data file first
    new_data_path = Path(r"c:\Users\ameya\Desktop\archive\Data.csv")
    
    if new_data_path.exists():
        print(f"[Backend] Loading data from {new_data_path}")
        df = pd.read_csv(new_data_path)
        
        # Map columns to expected format
        column_mapping = {
            'device_usage_minutes': 'device_hours_per_day',  # Will convert hours to minutes
            'notifications_count': 'notifications_per_day',
            'sleep_hours': 'sleep_hours',
            'late_night_usage_minutes': 'social_media_mins',  # Using social media as proxy
            'app_switches_count': 'phone_unlocks',  # Using unlocks as proxy
            'longest_focus_session_minutes': 'study_mins',  # Using study time as proxy
            'productivity_level': 'productivity_score'
        }
        
        # Create new dataframe with mapped columns
        mapped_df = pd.DataFrame()
        
        # Convert device hours to minutes
        if 'device_hours_per_day' in df.columns:
            mapped_df['device_usage_minutes'] = (df['device_hours_per_day'] * 60).astype(int)
        
        # Direct mappings
        for target_col, source_col in column_mapping.items():
            if target_col != 'device_usage_minutes' and source_col in df.columns:
                mapped_df[target_col] = df[source_col]
        
        # Special mapping for focus_time_minutes - use focus_score if available
        if 'focus_score' in df.columns:
            mapped_df['focus_time_minutes'] = df['focus_score']
        elif 'study_mins' in df.columns:
            mapped_df['focus_time_minutes'] = df['study_mins']
        else:
            mapped_df['focus_time_minutes'] = 0
        
        # Add date column (generate sequential dates)
        start_date = pd.Timestamp('2026-01-01')
        mapped_df['date'] = pd.date_range(start=start_date, periods=len(mapped_df), freq='D')
        
        # Ensure all required columns exist with defaults
        required_columns = [
            'device_usage_minutes', 'notifications_count', 'focus_time_minutes', 
            'sleep_hours', 'late_night_usage_minutes', 'productivity_level',
            'app_switches_count', 'longest_focus_session_minutes'
        ]
        
        for col in required_columns:
            if col not in mapped_df.columns:
                if col == 'focus_time_minutes':
                    # Use study_mins as proxy for focus_time
                    mapped_df[col] = df.get('study_mins', 0)
                else:
                    mapped_df[col] = 0
        
        print(f"[Backend] Mapped {len(df)} records from new data source")
        return mapped_df
    
    # Fallback to original sample data
    data_dir = Path(__file__).parent
    csv_path = data_dir / 'sample_data.csv'
    
    if csv_path.exists():
        print(f"[Backend] Loading sample data from {csv_path}")
        return pd.read_csv(csv_path)
    else:
        print("[Backend] Generating synthetic sample data")
        df = generate_sample_data(days=60)
        # Optionally save for later use
        df.to_csv(csv_path, index=False)
        return df


def _find_column(df: pd.DataFrame, candidates: list[str]) -> str | None:
    lower_map = {col.strip().lower(): col for col in df.columns}
    for candidate in candidates:
        if candidate in lower_map:
            return lower_map[candidate]
    return None


def _normalize_uploaded_df(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize supported uploaded CSV fields into the analytics schema."""
    df = df.copy()
    # Handle BOM in column names (common in CSV files from Excel/Windows)
    df.columns = df.columns.str.lstrip('\ufeff')
    lower_columns = {col.strip().lower(): col for col in df.columns}

    if 'date' not in lower_columns:
        if len(df) == 0:
            raise ValueError('Uploaded file is empty')

        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=len(df) - 1)
        df['date'] = pd.date_range(start=start_date, periods=len(df), freq='D')
    else:
        df.rename(columns={lower_columns['date']: 'date'}, inplace=True)

    column_aliases = {
        'device_usage_minutes': ['device_usage_minutes', 'device_hours_per_day', 'device_hours', 'device_usage_mins'],
        'notifications_count': ['notifications_count', 'notifications_per_day', 'notifications', 'notification_count'],
        'focus_time_minutes': ['focus_time_minutes', 'study_mins', 'study_minutes', 'focus_mins', 'focus_minutes'],
        'sleep_hours': ['sleep_hours', 'sleep'],
        'productivity_level': ['productivity_level', 'productivity_score', 'productivity'],
        'app_switches_count': ['app_switches_count', 'phone_unlocks', 'unlock_count'],
        'late_night_usage_minutes': ['late_night_usage_minutes', 'social_media_mins', 'social_media_minutes', 'late_night_minutes'],
        'longest_focus_session_minutes': ['longest_focus_session_minutes', 'longest_focus', 'longest_focus_minutes'],
    }

    for target, aliases in column_aliases.items():
        if target not in df.columns:
            source = _find_column(df, aliases)
            if source is not None:
                source_key = source.strip().lower()
                if target == 'device_usage_minutes' and source_key in ['device_hours_per_day', 'device_hours', 'device_usage_mins']:
                    df[target] = (
                        pd.to_numeric(df[source], errors='coerce') * 60
                    ).round().astype('Int64')
                elif target == 'late_night_usage_minutes' and source_key in ['social_media_mins', 'social_media_minutes']:
                    df[target] = (
                        pd.to_numeric(df[source], errors='coerce') / 2
                    ).round().astype('Int64')
                elif target == 'longest_focus_session_minutes' and source_key in ['longest_focus', 'longest_focus_minutes']:
                    df[target] = pd.to_numeric(df[source], errors='coerce')
                else:
                    df.rename(columns={source: target}, inplace=True)

    if 'longest_focus_session_minutes' not in df.columns and 'focus_time_minutes' in df.columns:
        focus_time = pd.to_numeric(df['focus_time_minutes'], errors='coerce')
        df['longest_focus_session_minutes'] = (
            focus_time / 3
        ).clip(lower=5).round().astype('Int64')

    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    if df['date'].isna().any():
        raise ValueError(
            'Could not parse date values in uploaded CSV. Provide a valid date column or upload a file without malformed date values.'
        )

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


async def process_uploaded_file(file: UploadFile) -> pd.DataFrame:
    """Process an uploaded CSV file"""
    content = await file.read()
    df = pd.read_csv(io.BytesIO(content))
    df = _normalize_uploaded_df(df)
    
    required_columns = {
        'date', 'device_usage_minutes', 'notifications_count',
        'focus_time_minutes', 'sleep_hours'
    }
    
    if not required_columns.issubset(set(df.columns)):
        missing = required_columns - set(df.columns)
        raise ValueError(f"Missing required columns after normalization: {missing}")
    
    return df
