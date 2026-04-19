'use client';

import { useEffect, useState } from 'react';
import { apiClient } from '@/lib/api';
import {
  Metrics,
  InsightsResponse,
  PersonasResponse,
  WarRoomStatus,
  TimeSeriesResponse,
  PredictionResponse,
} from '@/lib/types';
import { WarRoomStatusIndicator } from '@/components/warroom/status-indicator';
import { KPICards } from '@/components/warroom/kpi-cards';
import { TrendChart } from '@/components/charts/trend-chart';
import { PersonaCards } from '@/components/personas/persona-cards';
import { InsightPanel } from '@/components/insights/insight-panel';
import { Header } from '@/components/dashboard/header';
import { Card } from '@/components/ui/card';
import { Spinner } from '@/components/ui/spinner';

export function MainDashboard() {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [metrics, setMetrics] = useState<Metrics | null>(null);
  const [insights, setInsights] = useState<InsightsResponse | null>(null);
  const [personas, setPersonas] = useState<PersonasResponse | null>(null);
  const [warRoomStatus, setWarRoomStatus] = useState<WarRoomStatus | null>(null);
  const [timeSeries, setTimeSeries] = useState<TimeSeriesResponse | null>(null);
  const [prediction, setPrediction] = useState<PredictionResponse | null>(null);

  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true);
        setError(null);

        // Fetch all data in parallel
        const [metricsData, insightsData, personasData, statusData, timeSeriesData, predictionData] =
          await Promise.all([
            apiClient.getMetrics(),
            apiClient.getInsights(),
            apiClient.getPersonas(),
            apiClient.getWarRoomStatus(),
            apiClient.getTimeSeries(),
            apiClient.getPrediction(),
          ]);

        setMetrics(metricsData);
        setInsights(insightsData);
        setPersonas(personasData);
        setWarRoomStatus(statusData);
        setTimeSeries(timeSeriesData);
        setPrediction(predictionData);
      } catch (err) {
        console.error('[Dashboard] Failed to load data:', err);
        setError(
          'Failed to load data from backend. Make sure the API server is running on http://localhost:8000'
        );
      } finally {
        setLoading(false);
      }
    };

    loadData();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-800 flex items-center justify-center">
        <div className="text-center">
          <Spinner className="mx-auto mb-4" />
          <p className="text-slate-300">Loading War Room data...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-800">
        <Header />
        <main className="container mx-auto px-4 py-8">
          <Card className="bg-red-900/20 border-red-700/50 p-6">
            <h2 className="text-lg font-semibold text-red-200 mb-2">Connection Error</h2>
            <p className="text-red-100/80 mb-4">{error}</p>
            <p className="text-sm text-red-100/60">
              To run the backend locally:
            </p>
            <code className="block bg-slate-900 p-3 rounded mt-2 text-xs text-slate-200 overflow-auto">
              cd scripts && bash run_backend.sh
            </code>
          </Card>
        </main>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-800">
      <Header />

      <main className="container mx-auto px-4 py-8 space-y-8">
        {/* War Room Status - Top Priority */}
        {warRoomStatus && (
          <section>
            <h2 className="text-2xl font-bold text-slate-100 mb-4">War Room Status</h2>
            <WarRoomStatusIndicator status={warRoomStatus} />
          </section>
        )}

        {/* KPI Cards */}
        {metrics && (
          <section>
            <h2 className="text-2xl font-bold text-slate-100 mb-4">Key Performance Indicators</h2>
            <KPICards metrics={metrics} />
          </section>
        )}

        {/* Prediction Section */}
        {prediction && !prediction.error && (
          <section>
            <h2 className="text-2xl font-bold text-slate-100 mb-4">AI Prediction</h2>
            <Card className="bg-gradient-to-r from-blue-900/20 to-purple-900/20 border-blue-700/50 p-6">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-lg font-semibold text-slate-100 mb-2">
                    Predicted Productivity Tomorrow
                  </h3>
                  <p className="text-3xl font-bold text-blue-300 mb-1">
                    {prediction.predicted_productivity?.toFixed(1)}%
                  </p>
                  <p className="text-sm text-slate-300">
                    Confidence: {prediction.confidence}
                  </p>
                </div>
                <div className="text-6xl opacity-20">🔮</div>
              </div>
            </Card>
          </section>
        )}

        {/* Charts Section */}
        {timeSeries && (
          <section>
            <h2 className="text-2xl font-bold text-slate-100 mb-4">Trends & Patterns</h2>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <TrendChart data={timeSeries.daily_data} />
            </div>
          </section>
        )}

        {/* Personas Section */}
        {personas && (
          <section>
            <h2 className="text-2xl font-bold text-slate-100 mb-4">Your Digital Personas</h2>
            <PersonaCards personas={personas} />
          </section>
        )}

        {/* Insights Section */}
        {insights && (
          <section>
            <h2 className="text-2xl font-bold text-slate-100 mb-4">Key Insights</h2>
            <InsightPanel insights={insights} />
          </section>
        )}
      </main>
    </div>
  );
}
