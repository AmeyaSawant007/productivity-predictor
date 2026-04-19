import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from models import InsightItem, PersonaScore
from .ml_model import ProductivityPredictor


class DataProcessor:
    """Main analytics processor for digital wellbeing data"""
    
    def __init__(self):
        self.df = None
        self.data_loaded = False
        self.metrics_cache = None
        self.insights_cache = None
        self.predictor = ProductivityPredictor()
    
    def load_data(self, df: pd.DataFrame):
        """Load and prepare data"""
        self.df = df.copy()
        self.df['date'] = pd.to_datetime(self.df['date'])
        self.data_loaded = True
        # Clear caches
        self.metrics_cache = None
        self.insights_cache = None
        # Train ML model
        training_result = self.predictor.train_model(self.df)
        print(f"[Processor] ML Model training result: {training_result}")
        print(f"[Processor] Loaded {len(self.df)} records")
    
    def get_data_summary(self) -> Dict[str, Any]:
        """Get summary statistics"""
        if not self.data_loaded:
            return {}
        
        date_min = self.df['date'].min()
        date_max = self.df['date'].max()
        date_range = f"{date_min.strftime('%Y-%m-%d')} to {date_max.strftime('%Y-%m-%d')}"
        
        return {
            'total_days': len(self.df),
            'date_range': date_range,
            'records_processed': len(self.df),
        }
    
    def compute_metrics(self) -> Dict[str, Any]:
        """Compute all metrics: focus, productivity, sleep, notifications, device dependency"""
        if not self.data_loaded:
            return {}
        
        # Focus Score: based on focus time and focus sessions (improved formula with better sensitivity)
        avg_focus_time = self.df['focus_time_minutes'].mean()
        avg_longest_session = self.df['longest_focus_session_minutes'].mean() if 'longest_focus_session_minutes' in self.df.columns else 0
        # Better formula: more sensitive to changes
        # Max focus from consistent work: (avg_focus_time / 300) * 50
        # Max from long sessions: (avg_longest_session / 90) * 50
        focus_score = (avg_focus_time / 300 * 50) + (avg_longest_session / 90 * 50)
        focus_score = np.clip(focus_score, 0, 100)
        
        # Productivity Score: based on productivity level and app switches
        avg_productivity = self.df['productivity_level'].mean()
        avg_app_switches = self.df['app_switches_count'].mean() if 'app_switches_count' in self.df.columns else 50
        app_switch_penalty = (avg_app_switches / 100) * 20  # More switches = lower score
        productivity_score = avg_productivity - app_switch_penalty
        productivity_score = np.clip(productivity_score, 0, 100)
        
        # Sleep Quality Score: based on sleep hours and late night usage
        avg_sleep = self.df['sleep_hours'].mean()
        avg_late_night = self.df['late_night_usage_minutes'].mean() if 'late_night_usage_minutes' in self.df.columns else 0
        sleep_score = (avg_sleep / 8 * 70) + (1 - min(avg_late_night / 120, 1)) * 30
        sleep_score = np.clip(sleep_score, 0, 100)
        
        # Notification Load Score: higher = more notifications (inverted for dashboard)
        avg_notifications = self.df['notifications_count'].mean()
        # Normalize: assume normal is 40-50 per day
        notification_score = min((avg_notifications / 50) * 100, 100)
        
        # Device Dependency Score: based on total device hours and frequency of use
        avg_device_hours = self.df['device_usage_minutes'].mean() / 60
        device_dependency_score = (avg_device_hours / 12) * 100
        device_dependency_score = np.clip(device_dependency_score, 0, 100)
        
        # Calculate trends (compare last 7 days to previous 7 days)
        if len(self.df) >= 14:
            recent = self.df.tail(7)
            previous = self.df.iloc[-14:-7]
            
            trend_focus = self._calculate_trend(recent['focus_time_minutes'].mean(), previous['focus_time_minutes'].mean())
            trend_productivity = self._calculate_trend(recent['productivity_level'].mean(), previous['productivity_level'].mean())
            trend_sleep = self._calculate_trend(recent['sleep_hours'].mean(), previous['sleep_hours'].mean())
            trend_notifications = self._calculate_trend(-recent['notifications_count'].mean(), -previous['notifications_count'].mean())  # Inverted
        else:
            trend_focus = trend_productivity = trend_sleep = trend_notifications = "stable"
        
        return {
            'focus_score': round(focus_score, 1),
            'productivity_score': round(productivity_score, 1),
            'sleep_quality_score': round(sleep_score, 1),
            'notification_load_score': round(notification_score, 1),
            'device_dependency_score': round(device_dependency_score, 1),
            'trend_focus': trend_focus,
            'trend_productivity': trend_productivity,
            'trend_sleep': trend_sleep,
            'trend_notifications': trend_notifications,
        }
    
    def _calculate_trend(self, recent: float, previous: float) -> str:
        """Calculate trend direction"""
        if recent > previous * 1.05:
            return "up"
        elif recent < previous * 0.95:
            return "down"
        else:
            return "stable"
    
    def get_timeseries_data(self) -> Dict[str, List[Dict[str, Any]]]:
        """Get time-series data for charts"""
        if not self.data_loaded:
            return {"daily_data": []}
        
        df_sorted = self.df.sort_values('date').reset_index(drop=True)
        
        daily_data = []
        for _, row in df_sorted.iterrows():
            daily_data.append({
                'date': row['date'].strftime('%Y-%m-%d'),
                'device_hours': round(row['device_usage_minutes'] / 60, 1),
                'focus_minutes': int(row['focus_time_minutes']),
                'notifications': int(row['notifications_count']),
                'sleep_hours': row['sleep_hours'],
                'productivity': row['productivity_level'],
            })
        
        return {'daily_data': daily_data}
    
    def generate_insights(self) -> Dict[str, Any]:
        """Generate narrative insights about patterns"""
        if not self.data_loaded:
            return {'insights': [], 'summary': ''}
        
        insights_list = []
        
        # Insight 1: Focus vs Notifications correlation
        if len(self.df) > 0:
            high_notif_days = self.df[self.df['notifications_count'] > self.df['notifications_count'].quantile(0.75)]
            low_notif_days = self.df[self.df['notifications_count'] <= self.df['notifications_count'].quantile(0.25)]
            
            high_notif_focus = high_notif_days['focus_time_minutes'].mean() if len(high_notif_days) > 0 else 0
            low_notif_focus = low_notif_days['focus_time_minutes'].mean() if len(low_notif_days) > 0 else 0
            
            if low_notif_focus > high_notif_focus * 1.2:
                confidence = min((low_notif_focus - high_notif_focus) / high_notif_focus * 100, 95)
                insights_list.append(InsightItem(
                    title="Notification Impact on Focus",
                    description=f"Days with fewer notifications ({int(low_notif_days['notifications_count'].mean())} avg) show {int((low_notif_focus - high_notif_focus))} more minutes of focus time.",
                    confidence=confidence,
                    metric_support="focus_score"
                ))
        
        # Insight 2: Sleep and late-night usage
        if 'late_night_usage_minutes' in self.df.columns:
            high_late_night = self.df[self.df['late_night_usage_minutes'] > self.df['late_night_usage_minutes'].quantile(0.75)]
            low_late_night = self.df[self.df['late_night_usage_minutes'] <= self.df['late_night_usage_minutes'].quantile(0.25)]
            
            if len(high_late_night) > 0 and len(low_late_night) > 0:
                high_late_sleep = high_late_night['sleep_hours'].mean()
                low_late_sleep = low_late_night['sleep_hours'].mean()
                
                if low_late_sleep > high_late_sleep * 1.1:
                    insights_list.append(InsightItem(
                        title="Late-Night Usage Impacts Sleep",
                        description=f"Nights with heavy device use ({int(high_late_night['late_night_usage_minutes'].mean())} min) correlate with {round(high_late_sleep, 1)} hours of sleep vs {round(low_late_sleep, 1)} on lighter nights.",
                        confidence=75,
                        metric_support="sleep_quality_score"
                    ))
        
        # Insight 3: Device dependency trend
        if len(self.df) >= 7:
            recent_7 = self.df.tail(7)
            device_hours_trend = recent_7['device_usage_minutes'].mean() / 60
            
            if device_hours_trend > 7:
                insights_list.append(InsightItem(
                    title="High Device Dependency Pattern",
                    description=f"Your device usage averages {round(device_hours_trend, 1)} hours daily. Consider setting screen time boundaries.",
                    confidence=88,
                    metric_support="device_dependency_score"
                ))
        
        # Insight 4: Productivity variations
        productivity_std = self.df['productivity_level'].std()
        if productivity_std > 15:
            insights_list.append(InsightItem(
                title="Inconsistent Productivity Patterns",
                description=f"Productivity scores vary significantly (std: {round(productivity_std, 1)}). Some days are much better than others. Identifying triggers could help stabilize performance.",
                confidence=72,
                metric_support="productivity_score"
            ))
        
        # Insight 5: App switching frequency
        if 'app_switches_count' in self.df.columns:
            avg_switches = self.df['app_switches_count'].mean()
            if avg_switches > 50:
                insights_list.append(InsightItem(
                    title="High App Switching Activity",
                    description=f"Average {int(avg_switches)} app switches per day indicates frequent context switching. This fragments attention and reduces deep work.",
                    confidence=82,
                    metric_support="focus_score"
                ))
        
        summary = f"Analyzed {len(self.df)} days of digital activity. {len(insights_list)} key patterns identified."
        
        return {
            'insights': insights_list,
            'summary': summary,
        }
    
    def classify_personas(self) -> Dict[str, Any]:
        """Classify user into personas based on metrics"""
        if not self.data_loaded:
            return {'top_personas': [], 'dominant_persona': 'Unknown'}
        
        metrics = self.compute_metrics()
        
        # Persona definitions (rule-based)
        personas_scores = {}
        
        # Overloaded Multitasker: High notifications + fragmented focus + high device dependency
        overloaded_score = (
            metrics['notification_load_score'] * 0.4 +
            (100 - metrics['focus_score']) * 0.3 +  # Inverted
            metrics['device_dependency_score'] * 0.3
        )
        personas_scores['Overloaded Multitasker'] = overloaded_score
        
        # Night Owl Operator: Late night usage + irregular sleep + high productivity variance
        night_owl_score = (
            (100 - metrics['sleep_quality_score']) * 0.4 +
            metrics['device_dependency_score'] * 0.3 +
            (self.df.get('late_night_usage_minutes', pd.Series([0])).mean() / 60) * 0.3 * 100
        )
        personas_scores['Night Owl Operator'] = min(night_owl_score, 100)
        
        # Balanced Performer: Good across all metrics
        balanced_score = (
            metrics['focus_score'] * 0.25 +
            metrics['productivity_score'] * 0.25 +
            metrics['sleep_quality_score'] * 0.25 +
            (100 - metrics['notification_load_score']) * 0.25
        )
        personas_scores['Balanced Performer'] = balanced_score
        
        # Deep Work Specialist: High focus + long sessions + low notifications
        deepwork_score = (
            metrics['focus_score'] * 0.4 +
            (self.df.get('longest_focus_session_minutes', pd.Series([30])).mean() / 60) * 0.3 * 100 +
            (100 - metrics['notification_load_score']) * 0.3
        )
        personas_scores['Deep Work Specialist'] = deepwork_score
        
        # Sort by score
        sorted_personas = sorted(personas_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Create persona response objects
        top_personas_list = []
        persona_traits = {
            'Overloaded Multitasker': ['High notifications', 'Fragmented focus', 'Frequent distractions'],
            'Night Owl Operator': ['Late-night usage', 'Irregular sleep', 'Off-hours productivity'],
            'Balanced Performer': ['Consistent focus', 'Regular sleep', 'Stable productivity'],
            'Deep Work Specialist': ['Long focus sessions', 'Few interruptions', 'High concentration'],
        }
        
        for name, score in sorted_personas[:3]:
            if score > 0:
                top_personas_list.append(PersonaScore(
                    name=name,
                    match_percentage=round(score, 1),
                    traits=persona_traits.get(name, []),
                    explanation=f"Matches {round(score, 1)}% of your current behavior patterns"
                ))
        
        dominant = sorted_personas[0][0] if sorted_personas else "Unknown"
        
        return {
            'top_personas': top_personas_list,
            'dominant_persona': dominant,
        }
    
    def get_warroom_status(self) -> Dict[str, Any]:
        """Determine overall war room status"""
        if not self.data_loaded:
            return {
                'status': 'unknown',
                'status_color': 'gray',
                'overall_score': 0,
                'primary_threat': 'No data available',
            }
        
        metrics = self.compute_metrics()
        
        # Calculate overall score (weighted average of positive metrics)
        overall_score = (
            metrics['focus_score'] * 0.25 +
            metrics['productivity_score'] * 0.25 +
            metrics['sleep_quality_score'] * 0.25 +
            (100 - metrics['notification_load_score']) * 0.25
        )
        
        # Determine status
        if overall_score >= 75:
            status = "thriving"
            color = "green"
            threat = "None - Digital wellbeing is healthy"
        elif overall_score >= 60:
            status = "balanced"
            color = "blue"
            threat = "Minor optimization opportunities"
        elif overall_score >= 45:
            status = "distracted"
            color = "yellow"
            # Identify primary threat
            if metrics['notification_load_score'] > 70:
                threat = "High notification load fragmenting focus"
            elif metrics['device_dependency_score'] > 70:
                threat = "Excessive device dependency"
            else:
                threat = "Focus and productivity need improvement"
        else:
            status = "overloaded"
            color = "red"
            # Identify primary threat
            if metrics['notification_load_score'] > 80:
                threat = "Critical notification overload"
            elif metrics['sleep_quality_score'] < 40:
                threat = "Sleep deprivation affecting all metrics"
            else:
                threat = "Digital wellbeing is significantly compromised"
        
        return {
            'status': status,
            'status_color': color,
            'overall_score': round(overall_score, 1),
            'primary_threat': threat,
        }
    
    def predict_productivity(self, features: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        """Predict next day's productivity level"""
        if not self.data_loaded:
            return {"error": "No data loaded"}
        
        if features is None:
            # Use recent averages as features
            recent_days = min(7, len(self.df))
            recent = self.df.tail(recent_days)
            features = {
                'device_usage_minutes': recent['device_usage_minutes'].mean(),
                'notifications_count': recent['notifications_count'].mean(),
                'sleep_hours': recent['sleep_hours'].mean(),
                'late_night_usage_minutes': recent['late_night_usage_minutes'].mean(),
                'app_switches_count': recent['app_switches_count'].mean(),
                'longest_focus_session_minutes': recent['longest_focus_session_minutes'].mean(),
            }
        
        return self.predictor.predict_productivity(features)
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the ML model"""
        return self.predictor.get_model_info()
