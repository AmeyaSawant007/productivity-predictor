import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
from typing import Dict, Any, Optional
import joblib
import os

class ProductivityPredictor:
    """ML model to predict productivity level based on digital wellbeing metrics"""
    
    def __init__(self):
        self.model = None
        self.trained = False
        self.model_path = os.path.join(os.path.dirname(__file__), 'productivity_model.pkl')
    
    def train_model(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Train the linear regression model on historical data"""
        if len(df) < 10:
            return {"error": "Not enough data to train model"}
        
        # Features for prediction - based on correlation analysis
        # Using features that have some correlation with productivity
        features = [
            'device_usage_minutes',  # device_hours_per_day (positive correlation)
            'notifications_count',   # notifications_per_day (negative correlation)
            'sleep_hours',           # sleep_hours (negative correlation)
            'late_night_usage_minutes', # social_media_mins (positive correlation)
            'app_switches_count',    # phone_unlocks (positive correlation)
            'focus_time_minutes',    # focus_score (negative correlation - but important for digital wellbeing)
        ]
        
        # Check if all features exist
        missing_features = [f for f in features if f not in df.columns]
        if missing_features:
            return {"error": f"Missing features: {missing_features}"}
        
        # Target variable
        target = 'productivity_level'
        if target not in df.columns:
            return {"error": f"Target column '{target}' not found"}
        
        # Prepare data - handle missing values
        X = df[features].fillna(df[features].mean())
        y = df[target]
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Train model
        self.model = LinearRegression()
        self.model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test)
        mse = mean_squared_error(y_test, y_pred)
        r2 = self.model.score(X_test, y_test)
        
        # Save model
        joblib.dump(self.model, self.model_path)
        self.trained = True
        self._last_r2 = r2  # Store R² for decision making
        
        return {
            "status": "trained",
            "mse": round(mse, 2),
            "r2_score": round(r2, 3),
            "samples_used": len(X_train) + len(X_test),
            "features_used": features
        }
    
    def predict_productivity(self, features: Dict[str, float]) -> Dict[str, Any]:
        """Predict productivity level for given features"""
        if not self.trained:
            # Try to load existing model
            if os.path.exists(self.model_path):
                self.model = joblib.load(self.model_path)
                self.trained = True
        
        # If we have a trained model and it performed reasonably well, use it
        if self.trained and hasattr(self, '_last_r2') and self._last_r2 > 0.1:
            # Use ML prediction
            feature_order = [
                'device_usage_minutes', 
                'notifications_count', 
                'sleep_hours', 
                'late_night_usage_minutes',
                'app_switches_count',
                'focus_time_minutes'
            ]
            
            try:
                X_input = np.array([[features.get(f, 0) for f in feature_order]])
                prediction = self.model.predict(X_input)[0]
                prediction = np.clip(prediction, 0, 100)
                
                return {
                    "predicted_productivity": round(prediction, 1),
                    "confidence": "medium",
                    "method": "ml_model"
                }
            except Exception as e:
                # Fall back to rule-based
                pass
        
        # Rule-based prediction based on digital wellbeing principles
        return self._rule_based_prediction(features)
    
    def _rule_based_prediction(self, features: Dict[str, float]) -> Dict[str, Any]:
        """Rule-based prediction when ML model is not reliable"""
        device_hours = features.get('device_usage_minutes', 0) / 60  # Convert to hours
        notifications = features.get('notifications_count', 50)
        sleep_hours = features.get('sleep_hours', 7)
        late_night = features.get('late_night_usage_minutes', 30)
        app_switches = features.get('app_switches_count', 40)
        focus_time = features.get('focus_time_minutes', 120)
        
        # Base productivity score
        base_score = 65
        
        # Adjust based on digital wellbeing factors
        # Device usage: optimal is 6-8 hours
        if device_hours < 6:
            device_penalty = (6 - device_hours) * 2  # Too little usage
        elif device_hours > 10:
            device_penalty = (device_hours - 10) * 3  # Too much usage
        else:
            device_penalty = 0  # Optimal range
        
        # Notifications: fewer is better
        notification_penalty = min(notifications / 10, 15)
        
        # Sleep: 7-9 hours is optimal
        if sleep_hours < 7:
            sleep_penalty = (7 - sleep_hours) * 2
        elif sleep_hours > 9:
            sleep_penalty = (sleep_hours - 9) * 1
        else:
            sleep_penalty = 0
        
        # Late night usage: less is better
        late_night_penalty = min(late_night / 10, 10)
        
        # App switches: moderate is good
        if app_switches < 20:
            switch_penalty = (20 - app_switches) * 0.5  # Too few switches
        elif app_switches > 60:
            switch_penalty = (app_switches - 60) * 0.3  # Too many switches
        else:
            switch_penalty = 0
        
        # Focus time: more is better
        focus_bonus = min(focus_time / 20, 10)
        
        # Calculate final score
        total_penalty = device_penalty + notification_penalty + sleep_penalty + late_night_penalty + switch_penalty
        prediction = base_score - total_penalty + focus_bonus
        prediction = np.clip(prediction, 30, 95)
        
        return {
            "predicted_productivity": round(prediction, 1),
            "confidence": "medium",
            "method": "rule_based",
            "factors": {
                "device_usage_penalty": round(device_penalty, 1),
                "notification_penalty": round(notification_penalty, 1),
                "sleep_penalty": round(sleep_penalty, 1),
                "late_night_penalty": round(late_night_penalty, 1),
                "switch_penalty": round(switch_penalty, 1),
                "focus_bonus": round(focus_bonus, 1)
            }
        }
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the trained model"""
        if not self.trained and os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
            self.trained = True
        
        if not self.trained:
            return {"status": "not_trained"}
        
        return {
            "status": "trained",
            "model_type": "Linear Regression",
            "features": [
                'device_usage_minutes', 
                'notifications_count', 
                'sleep_hours', 
                'late_night_usage_minutes',
                'app_switches_count',
                'longest_focus_session_minutes'
            ],
            "target": "productivity_level"
        }