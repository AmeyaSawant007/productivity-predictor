'use client';

import { useState } from 'react';
import {
  Metrics,
  InsightsResponse,
  PersonasResponse,
  WarRoomStatus,
} from '@/lib/types';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Spinner } from '@/components/ui/spinner';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Header } from '@/components/dashboard/header';

interface PredictionForm {
  device_hours_per_day: number;
  study_hours: number;
  sleep_hours: number;
}

export default function PredictPage() {
  const [formData, setFormData] = useState<PredictionForm>({
    device_hours_per_day: 0,
    study_hours: 0,
    sleep_hours: 8,
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [results, setResults] = useState<{
    metrics: Metrics;
    insights: InsightsResponse;
    personas: PersonasResponse;
    warRoomStatus: WarRoomStatus;
  } | null>(null);

  const handleInputChange = (field: keyof PredictionForm, value: string) => {
    setFormData(prev => ({
      ...prev,
      [field]: parseFloat(value) || 0
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const predictionData = {
        date: new Date().toISOString().split('T')[0],
        device_hours_per_day: formData.device_hours_per_day,
        study_mins: formData.study_hours * 60,
        sleep_hours: formData.sleep_hours,
      };

      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/predict`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(predictionData),
      });

      if (!response.ok) {
        throw new Error(`Prediction failed: ${response.status}`);
      }

      const predictionResults = await response.json();
      setResults(predictionResults);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Prediction failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950">
      <Header />
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-slate-50 mb-2">
              Digital Wellbeing Predictor
            </h1>
            <p className="text-slate-400">
              Enter only your device hours, study minutes, and sleep hours. The machine will infer the remaining digital activity metrics automatically.
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Input Form */}
            <Card className="bg-slate-900 border-slate-800">
              <CardHeader>
                <CardTitle className="text-slate-50">Activity Details</CardTitle>
                <CardDescription className="text-slate-400">
                  Enter your daily digital activity metrics
                </CardDescription>
              </CardHeader>
              <CardContent>
                <form onSubmit={handleSubmit} className="space-y-4">
                          <div className="grid grid-cols-1 gap-4">
                    <div>
                      <Label htmlFor="device_hours" className="text-slate-300">
                        Device Hours/Day
                      </Label>
                      <Input
                        id="device_hours"
                        type="number"
                        step="0.5"
                        min="0"
                        value={formData.device_hours_per_day}
                        onChange={(e) => handleInputChange('device_hours_per_day', e.target.value)}
                        className="bg-slate-800 border-slate-700 text-slate-50"
                      />
                    </div>
                    <div>
                      <Label htmlFor="study_hours" className="text-slate-300">
                        Study Hours/Day
                      </Label>
                      <Input
                        id="study_hours"
                        type="number"
                        step="0.5"
                        min="0"
                        value={formData.study_hours}
                        onChange={(e) => handleInputChange('study_hours', e.target.value)}
                        className="bg-slate-800 border-slate-700 text-slate-50"
                      />
                    </div>
                    <div>
                      <Label htmlFor="sleep_hours" className="text-slate-300">
                        Sleep Hours/Day
                      </Label>
                      <Input
                        id="sleep_hours"
                        type="number"
                        step="0.5"
                        min="0"
                        value={formData.sleep_hours}
                        onChange={(e) => handleInputChange('sleep_hours', e.target.value)}
                        className="bg-slate-800 border-slate-700 text-slate-50"
                      />
                    </div>
                  </div>
                  <Button
                    type="submit"
                    disabled={loading}
                    className="w-full bg-blue-600 hover:bg-blue-700"
                  >
                    {loading ? (
                      <>
                        <Spinner className="mr-2 h-4 w-4" />
                        Analyzing...
                      </>
                    ) : (
                      'Get Predictions'
                    )}
                  </Button>
                </form>
              </CardContent>
            </Card>

            {/* Results */}
            <div className="space-y-6">
              {error && (
                <Alert className="bg-red-900/50 border-red-800">
                  <AlertDescription className="text-red-200">
                    {error}
                  </AlertDescription>
                </Alert>
              )}

              {results && (
                <>
                  <Card className="bg-slate-900 border-slate-800">
                    <CardHeader>
                      <CardTitle className="text-slate-50">Predicted Metrics</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <p className="text-sm text-slate-400">Focus Score</p>
                          <p className="text-2xl font-bold text-blue-400">
                            {results.metrics.focus_score}/100
                          </p>
                        </div>
                        <div>
                          <p className="text-sm text-slate-400">Productivity Score</p>
                          <p className="text-2xl font-bold text-green-400">
                            {results.metrics.productivity_score}/100
                          </p>
                        </div>
                        <div>
                          <p className="text-sm text-slate-400">Sleep Quality</p>
                          <p className="text-2xl font-bold text-purple-400">
                            {results.metrics.sleep_quality_score}/100
                          </p>
                        </div>
                        <div>
                          <p className="text-sm text-slate-400">Device Dependency</p>
                          <p className="text-2xl font-bold text-orange-400">
                            {results.metrics.device_dependency_score}/100
                          </p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="bg-slate-900 border-slate-800">
                    <CardHeader>
                      <CardTitle className="text-slate-50">War Room Status</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="flex items-center gap-4">
                        <div
                          className={`w-4 h-4 rounded-full ${
                            results.warRoomStatus.status_color === 'green'
                              ? 'bg-green-500'
                              : results.warRoomStatus.status_color === 'yellow'
                              ? 'bg-yellow-500'
                              : 'bg-red-500'
                          }`}
                        />
                        <div>
                          <p className="text-lg font-semibold text-slate-50 capitalize">
                            {results.warRoomStatus.status}
                          </p>
                          <p className="text-sm text-slate-400">
                            {results.warRoomStatus.primary_threat}
                          </p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>

                  <Card className="bg-slate-900 border-slate-800">
                    <CardHeader>
                      <CardTitle className="text-slate-50">Key Insights</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-3">
                        {results.insights.insights.slice(0, 3).map((insight, index) => (
                          <div key={index} className="p-3 bg-slate-800 rounded-lg">
                            <p className="text-sm font-medium text-slate-50">
                              {insight.title}
                            </p>
                            <p className="text-xs text-slate-400 mt-1">
                              {insight.description}
                            </p>
                          </div>
                        ))}
                      </div>
                    </CardContent>
                  </Card>
                </>
              )}
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}