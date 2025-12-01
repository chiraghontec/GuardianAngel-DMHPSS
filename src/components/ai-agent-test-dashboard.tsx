'use client';

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Textarea } from '@/components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Progress } from '@/components/ui/progress';
import { 
  Brain, 
  Heart, 
  Activity, 
  AlertTriangle, 
  CheckCircle, 
  Loader2,
  BarChart3,
  MessageSquare,
  Stethoscope,
  TrendingUp,
  Shield
} from 'lucide-react';

interface HealthAnalysis {
  overallHealthScore: number;
  mentaHealthRisk: 'low' | 'medium' | 'high';
  keyInsights: string[];
  anomaliesDetected: Array<{
    date: string;
    type: string;
    severity: number;
    description: string;
  }>;
  recommendations: string[];
  mentalHealthIndicators: {
    stressPatterns: string;
    sleepQuality: string;
    activityConsistency: string;
    overallTrend: string;
  };
  correlations: Array<{
    metric1: string;
    metric2: string;
    correlation: number;
    interpretation: string;
  }>;
}

interface TextAnalysis {
  isBullying: boolean;
  bullyingSeverity?: number;
  isDepressive: boolean;
  depressiveSeverity?: number;
  explanation: string;
}

export default function AIAgentTestDashboard() {
  const [healthAnalysis, setHealthAnalysis] = useState<HealthAnalysis | null>(null);
  const [textAnalysis, setTextAnalysis] = useState<TextAnalysis | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  // Test inputs
  const [analysisType, setAnalysisType] = useState<string>('comprehensive');
  const [testText, setTestText] = useState<string>('');
  const [days, setDays] = useState<number>(30);

  const runHealthAnalysis = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch(`/api/ai-health-analysis?type=${analysisType}&days=${days}&userId=test-user`);
      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.error || 'Failed to analyze health data');
      }
      
      setHealthAnalysis(data.analysis);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
      console.error('Health analysis error:', err);
    } finally {
      setLoading(false);
    }
  };

  const runTextAnalysis = async () => {
    if (!testText.trim()) {
      setError('Please enter text to analyze');
      return;
    }
    
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch('/api/analyze-text', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: testText }),
      });
      
      const data = await response.json();
      
      if (!response.ok) {
        throw new Error(data.error || 'Failed to analyze text');
      }
      
      setTextAnalysis(data.analysis);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
      console.error('Text analysis error:', err);
    } finally {
      setLoading(false);
    }
  };

  const getRiskColor = (risk: string) => {
    switch (risk) {
      case 'low': return 'bg-green-500';
      case 'medium': return 'bg-yellow-500';
      case 'high': return 'bg-red-500';
      default: return 'bg-gray-500';
    }
  };

  const getSeverityColor = (severity: number) => {
    if (severity < 0.3) return 'bg-green-500';
    if (severity < 0.7) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  // Sample test texts for quick testing
  const sampleTexts = {
    neutral: "I'm going to study for my math exam tomorrow. Hope I do well!",
    bullying: "You're so stupid, nobody likes you. Why don't you just disappear?",
    depressive: "I feel so hopeless and empty. Nothing seems to matter anymore. I can't see a way out.",
    mixed: "Everyone hates me at school. I'm worthless and should just give up on everything."
  };

  return (
    <div className="max-w-7xl mx-auto p-6 space-y-6">
      <div className="text-center space-y-2">
        <h1 className="text-3xl font-bold flex items-center justify-center gap-2">
          <Brain className="h-8 w-8 text-primary" />
          Guardian Angel AI Agent Testing Dashboard
        </h1>
        <p className="text-muted-foreground">
          Test the AI agent's capabilities with Samsung Health vector data and text analysis
        </p>
      </div>

      {error && (
        <Alert className="border-red-200 bg-red-50">
          <AlertTriangle className="h-4 w-4 text-red-600" />
          <AlertDescription className="text-red-600">{error}</AlertDescription>
        </Alert>
      )}

      <Tabs defaultValue="health" className="w-full">
        <TabsList className="grid w-full grid-cols-2">
          <TabsTrigger value="health" className="flex items-center gap-2">
            <Heart className="h-4 w-4" />
            Health Data Analysis
          </TabsTrigger>
          <TabsTrigger value="text" className="flex items-center gap-2">
            <MessageSquare className="h-4 w-4" />
            Text Analysis
          </TabsTrigger>
        </TabsList>

        <TabsContent value="health" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Stethoscope className="h-5 w-5" />
                Samsung Health Vector Analysis
              </CardTitle>
              <CardDescription>
                Test AI analysis of vectorized Samsung Health data with different analysis types
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div>
                  <label className="text-sm font-medium">Analysis Type</label>
                  <Select value={analysisType} onValueChange={setAnalysisType}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="comprehensive">Comprehensive</SelectItem>
                      <SelectItem value="mental_health">Mental Health Focus</SelectItem>
                      <SelectItem value="anomaly_detection">Anomaly Detection</SelectItem>
                      <SelectItem value="recommendations">Recommendations</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <label className="text-sm font-medium">Days to Analyze</label>
                  <Select value={days.toString()} onValueChange={(v) => setDays(parseInt(v))}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="7">Last 7 days</SelectItem>
                      <SelectItem value="14">Last 14 days</SelectItem>
                      <SelectItem value="30">Last 30 days</SelectItem>
                      <SelectItem value="90">Last 90 days</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                <div className="flex items-end">
                  <Button 
                    onClick={runHealthAnalysis} 
                    disabled={loading}
                    className="w-full"
                  >
                    {loading ? (
                      <>
                        <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                        Analyzing...
                      </>
                    ) : (
                      <>
                        <BarChart3 className="h-4 w-4 mr-2" />
                        Run Analysis
                      </>
                    )}
                  </Button>
                </div>
              </div>

              {healthAnalysis && (
                <div className="space-y-4 mt-6">
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <Card>
                      <CardContent className="pt-6">
                        <div className="flex items-center justify-between">
                          <div>
                            <p className="text-sm font-medium">Health Score</p>
                            <p className="text-2xl font-bold">{healthAnalysis.overallHealthScore}/100</p>
                          </div>
                          <Activity className="h-8 w-8 text-primary" />
                        </div>
                        <Progress value={healthAnalysis.overallHealthScore} className="mt-2" />
                      </CardContent>
                    </Card>

                    <Card>
                      <CardContent className="pt-6">
                        <div className="flex items-center justify-between">
                          <div>
                            <p className="text-sm font-medium">Mental Health Risk</p>
                            <Badge className={`${getRiskColor(healthAnalysis.mentaHealthRisk)} text-white mt-1`}>
                              {healthAnalysis.mentaHealthRisk.toUpperCase()}
                            </Badge>
                          </div>
                          <Shield className="h-8 w-8 text-primary" />
                        </div>
                      </CardContent>
                    </Card>

                    <Card>
                      <CardContent className="pt-6">
                        <div className="flex items-center justify-between">
                          <div>
                            <p className="text-sm font-medium">Anomalies Detected</p>
                            <p className="text-2xl font-bold">{healthAnalysis.anomaliesDetected.length}</p>
                          </div>
                          <AlertTriangle className="h-8 w-8 text-orange-500" />
                        </div>
                      </CardContent>
                    </Card>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <Card>
                      <CardHeader>
                        <CardTitle className="text-lg">Key Insights</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <ul className="space-y-2">
                          {healthAnalysis.keyInsights.map((insight, idx) => (
                            <li key={idx} className="flex items-start gap-2">
                              <CheckCircle className="h-4 w-4 text-green-500 mt-0.5 flex-shrink-0" />
                              <span className="text-sm">{insight}</span>
                            </li>
                          ))}
                        </ul>
                      </CardContent>
                    </Card>

                    <Card>
                      <CardHeader>
                        <CardTitle className="text-lg">Mental Health Indicators</CardTitle>
                      </CardHeader>
                      <CardContent className="space-y-3">
                        <div>
                          <p className="text-sm font-medium">Stress Patterns</p>
                          <p className="text-sm text-muted-foreground">{healthAnalysis.mentalHealthIndicators.stressPatterns}</p>
                        </div>
                        <div>
                          <p className="text-sm font-medium">Sleep Quality</p>
                          <p className="text-sm text-muted-foreground">{healthAnalysis.mentalHealthIndicators.sleepQuality}</p>
                        </div>
                        <div>
                          <p className="text-sm font-medium">Overall Trend</p>
                          <p className="text-sm text-muted-foreground">{healthAnalysis.mentalHealthIndicators.overallTrend}</p>
                        </div>
                      </CardContent>
                    </Card>
                  </div>

                  {healthAnalysis.anomaliesDetected.length > 0 && (
                    <Card>
                      <CardHeader>
                        <CardTitle className="text-lg">Detected Anomalies</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-3">
                          {healthAnalysis.anomaliesDetected.map((anomaly, idx) => (
                            <div key={idx} className="border rounded-lg p-3">
                              <div className="flex items-center justify-between mb-2">
                                <span className="font-medium">{anomaly.type}</span>
                                <div className="flex items-center gap-2">
                                  <span className="text-sm text-muted-foreground">{anomaly.date}</span>
                                  <Badge className={`${getSeverityColor(anomaly.severity)} text-white`}>
                                    {(anomaly.severity * 100).toFixed(0)}%
                                  </Badge>
                                </div>
                              </div>
                              <p className="text-sm text-muted-foreground">{anomaly.description}</p>
                            </div>
                          ))}
                        </div>
                      </CardContent>
                    </Card>
                  )}

                  <Card>
                    <CardHeader>
                      <CardTitle className="text-lg">Recommendations</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <ul className="space-y-2">
                        {healthAnalysis.recommendations.map((rec, idx) => (
                          <li key={idx} className="flex items-start gap-2">
                            <TrendingUp className="h-4 w-4 text-blue-500 mt-0.5 flex-shrink-0" />
                            <span className="text-sm">{rec}</span>
                          </li>
                        ))}
                      </ul>
                    </CardContent>
                  </Card>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="text" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <MessageSquare className="h-5 w-5" />
                Text Content Analysis
              </CardTitle>
              <CardDescription>
                Test AI analysis for bullying detection and depressive content recognition
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-sm font-medium">Test Text</label>
                <Textarea
                  value={testText}
                  onChange={(e) => setTestText(e.target.value)}
                  placeholder="Enter text to analyze for bullying or depressive content..."
                  rows={4}
                  className="mt-1"
                />
              </div>

              <div>
                <label className="text-sm font-medium">Quick Test Samples</label>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mt-2">
                  {Object.entries(sampleTexts).map(([type, text]) => (
                    <Button
                      key={type}
                      variant="outline"
                      size="sm"
                      onClick={() => setTestText(text)}
                      className="text-xs"
                    >
                      {type.charAt(0).toUpperCase() + type.slice(1)}
                    </Button>
                  ))}
                </div>
              </div>

              <Button onClick={runTextAnalysis} disabled={loading || !testText.trim()}>
                {loading ? (
                  <>
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    Analyzing...
                  </>
                ) : (
                  <>
                    <Brain className="h-4 w-4 mr-2" />
                    Analyze Text
                  </>
                )}
              </Button>

              {textAnalysis && (
                <div className="space-y-4 mt-6">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <Card>
                      <CardHeader>
                        <CardTitle className="text-lg">Bullying Detection</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="flex items-center justify-between mb-2">
                          <span className="font-medium">Detected:</span>
                          <Badge className={textAnalysis.isBullying ? 'bg-red-500' : 'bg-green-500'}>
                            {textAnalysis.isBullying ? 'YES' : 'NO'}
                          </Badge>
                        </div>
                        {textAnalysis.isBullying && textAnalysis.bullyingSeverity && (
                          <div className="mt-2">
                            <span className="text-sm font-medium">Severity: {(textAnalysis.bullyingSeverity * 100).toFixed(0)}%</span>
                            <Progress value={textAnalysis.bullyingSeverity * 100} className="mt-1" />
                          </div>
                        )}
                      </CardContent>
                    </Card>

                    <Card>
                      <CardHeader>
                        <CardTitle className="text-lg">Depressive Content</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="flex items-center justify-between mb-2">
                          <span className="font-medium">Detected:</span>
                          <Badge className={textAnalysis.isDepressive ? 'bg-red-500' : 'bg-green-500'}>
                            {textAnalysis.isDepressive ? 'YES' : 'NO'}
                          </Badge>
                        </div>
                        {textAnalysis.isDepressive && textAnalysis.depressiveSeverity && (
                          <div className="mt-2">
                            <span className="text-sm font-medium">Severity: {(textAnalysis.depressiveSeverity * 100).toFixed(0)}%</span>
                            <Progress value={textAnalysis.depressiveSeverity * 100} className="mt-1" />
                          </div>
                        )}
                      </CardContent>
                    </Card>
                  </div>

                  <Card>
                    <CardHeader>
                      <CardTitle className="text-lg">Analysis Explanation</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <p className="text-sm">{textAnalysis.explanation}</p>
                    </CardContent>
                  </Card>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}