// Types for Digital War Room API responses

export interface Metrics {
  focus_score: number;
  productivity_score: number;
  sleep_quality_score: number;
  notification_load_score: number;
  device_dependency_score: number;
  trend_focus: 'up' | 'down' | 'stable';
  trend_productivity: 'up' | 'down' | 'stable';
  trend_sleep: 'up' | 'down' | 'stable';
  trend_notifications: 'up' | 'down' | 'stable';
}

export interface Insight {
  title: string;
  description: string;
  confidence: number;
  metric_support: string;
}

export interface InsightsResponse {
  insights: Insight[];
  summary: string;
}

export interface PersonaScore {
  name: string;
  match_percentage: number;
  traits: string[];
  explanation: string;
}

export interface PersonasResponse {
  top_personas: PersonaScore[];
  dominant_persona: string;
}

export interface WarRoomStatus {
  status: 'thriving' | 'balanced' | 'distracted' | 'overloaded' | 'unknown';
  status_color: 'green' | 'blue' | 'yellow' | 'red' | 'gray';
  overall_score: number;
  primary_threat: string;
  secondary_threat?: string;
}

export interface DataSummary {
  total_days: number;
  date_range: string;
  records_processed: number;
}

export interface DailyData {
  date: string;
  device_hours: number;
  focus_minutes: number;
  notifications: number;
  sleep_hours: number;
  productivity: number;
}

export interface TimeSeriesResponse {
  daily_data: DailyData[];
}

export interface HealthCheck {
  status: string;
  message: string;
}

export interface PredictionResponse {
  predicted_productivity?: number;
  confidence?: string;
  error?: string;
}
