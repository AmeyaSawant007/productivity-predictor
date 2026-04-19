import {
  Metrics,
  InsightsResponse,
  PersonasResponse,
  WarRoomStatus,
  DataSummary,
  TimeSeriesResponse,
  HealthCheck,
  PredictionResponse,
} from './types';

// Use environment variable or default to localhost for development
const API_BASE_URL =
  typeof window !== 'undefined'
    ? process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
    : process.env.API_URL || 'http://localhost:8000';

class APIClient {
  private baseUrl: string;

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl;
  }

  private async fetch<T>(endpoint: string): Promise<T> {
    try {
      const response = await fetch(`${this.baseUrl}${endpoint}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.status}`);
      }

      return response.json() as Promise<T>;
    } catch (error) {
      console.error(`[API] Error fetching ${endpoint}:`, error);
      throw error;
    }
  }

  async healthCheck(): Promise<HealthCheck> {
    return this.fetch<HealthCheck>('/health');
  }

  async getMetrics(): Promise<Metrics> {
    return this.fetch<Metrics>('/metrics');
  }

  async getInsights(): Promise<InsightsResponse> {
    return this.fetch<InsightsResponse>('/insights');
  }

  async getPersonas(): Promise<PersonasResponse> {
    return this.fetch<PersonasResponse>('/personas');
  }

  async getWarRoomStatus(): Promise<WarRoomStatus> {
    return this.fetch<WarRoomStatus>('/warroom-status');
  }

  async getDataSummary(): Promise<DataSummary> {
    return this.fetch<DataSummary>('/data/summary');
  }

  async getTimeSeries(): Promise<TimeSeriesResponse> {
    return this.fetch<TimeSeriesResponse>('/data/timeseries');
  }

  async getPrediction(): Promise<PredictionResponse> {
    return this.fetch<PredictionResponse>('/predict/productivity');
  }

  async uploadCSV(file: File): Promise<{ status: string; message: string }> {
    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch(`${this.baseUrl}/upload`, {
        method: 'POST',
        body: formData,
      });

      const json = await response.json();
      if (!response.ok) {
        throw new Error(json?.detail || json?.message || `Upload failed: ${response.status}`);
      }

      if (json?.status === 'error') {
        throw new Error(json.message || 'Upload failed');
      }

      return json;
    } catch (error) {
      console.error('[API] Error uploading file:', error);
      throw error;
    }
  }
}

export const apiClient = new APIClient();
