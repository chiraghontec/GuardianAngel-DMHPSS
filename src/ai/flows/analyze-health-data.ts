'use server';

/**
 * @fileOverview AI flow for analyzing Samsung Health vector data and providing insights.
 * 
 * This flow integrates with the vectorized Samsung Health data to provide:
 * - Health pattern analysis
 * - Anomaly detection
 * - Mental health correlations
 * - Personalized recommendations
 */

import {ai} from '@/ai/genkit';
import {z} from 'genkit';

const AnalyzeHealthDataInputSchema = z.object({
  healthVectors: z.array(z.object({
    date: z.string(),
    health_score: z.number(),
    stress_level_mean: z.number().optional(),
    daily_steps: z.number().optional(),
    heart_rate_mean: z.number().optional(),
    sleep_duration: z.number().optional(),
    exercise_duration: z.number().optional(),
    activity_level: z.number().optional(),
  })).describe("Array of daily health vectors"),
  analysisType: z.enum(["comprehensive", "mental_health", "anomaly_detection", "recommendations"])
    .describe("Type of analysis to perform"),
  userId: z.string().optional().describe("User ID for personalized insights"),
});

export type AnalyzeHealthDataInput = z.infer<typeof AnalyzeHealthDataInputSchema>;

const AnalyzeHealthDataOutputSchema = z.object({
  overallHealthScore: z.number().describe('Overall health score from 0-100'),
  mentaHealthRisk: z.enum(["low", "medium", "high"]).describe('Mental health risk level'),
  keyInsights: z.array(z.string()).describe('Key health insights from the data'),
  anomaliesDetected: z.array(z.object({
    date: z.string(),
    type: z.string(),
    severity: z.number(),
    description: z.string(),
  })).describe('Detected health anomalies'),
  recommendations: z.array(z.string()).describe('Personalized health recommendations'),
  mentalHealthIndicators: z.object({
    stressPatterns: z.string().describe('Analysis of stress patterns'),
    sleepQuality: z.string().describe('Sleep quality assessment'),
    activityConsistency: z.string().describe('Physical activity consistency'),
    overallTrend: z.string().describe('Overall mental health trend'),
  }).describe('Mental health specific indicators'),
  correlations: z.array(z.object({
    metric1: z.string(),
    metric2: z.string(),
    correlation: z.number(),
    interpretation: z.string(),
  })).describe('Significant health metric correlations'),
});

export type AnalyzeHealthDataOutput = z.infer<typeof AnalyzeHealthDataOutputSchema>;

export async function analyzeHealthData(input: AnalyzeHealthDataInput): Promise<AnalyzeHealthDataOutput> {
  return analyzeHealthDataFlow(input);
}

const analyzeHealthPrompt = ai.definePrompt({
  name: 'analyzeHealthPrompt',
  input: {schema: AnalyzeHealthDataInputSchema},
  output: {schema: AnalyzeHealthDataOutputSchema},
  prompt: `You are an AI health analyst specializing in mental health and wellbeing assessment for students. 

You will analyze Samsung Health fitness tracker data to provide comprehensive insights focusing on mental health implications.

Analysis Type: {{{analysisType}}}

Health Data: {{{healthVectors}}}

Guidelines for Analysis:
1. **Overall Health Score**: Calculate based on all available metrics (stress, activity, sleep, heart rate)
2. **Mental Health Risk**: Assess based on stress patterns, sleep quality, activity levels, and overall trends
3. **Key Insights**: Identify 3-5 most important patterns or concerns
4. **Anomaly Detection**: Flag unusual spikes/drops in metrics that could indicate mental health episodes
5. **Recommendations**: Provide specific, actionable advice for improvement
6. **Mental Health Indicators**: Focus on psychological wellbeing patterns
7. **Correlations**: Identify relationships between physical and mental health metrics

Pay special attention to:
- Stress level trends and spikes
- Sleep pattern disruptions
- Sudden activity level changes
- Heart rate variability patterns
- Consistency in daily routines

Consider that this is for student mental health monitoring, so focus on:
- Academic stress indicators
- Social activity patterns
- Sleep hygiene for students
- Exercise for mental wellbeing
- Early warning signs of depression/anxiety

Provide practical, student-focused recommendations.`,
});

const analyzeHealthDataFlow = ai.defineFlow(
  {
    name: 'analyzeHealthDataFlow',
    inputSchema: AnalyzeHealthDataInputSchema,
    outputSchema: AnalyzeHealthDataOutputSchema,
  },
  async input => {
    const {output} = await analyzeHealthPrompt(input);
    
    // Ensure we have valid output with defaults if needed
    if (output) {
      // Validate anomalies array
      if (!Array.isArray(output.anomaliesDetected)) {
        output.anomaliesDetected = [];
      }
      
      // Validate recommendations array
      if (!Array.isArray(output.recommendations)) {
        output.recommendations = ["Maintain regular sleep schedule", "Include daily physical activity"];
      }
      
      // Validate correlations array
      if (!Array.isArray(output.correlations)) {
        output.correlations = [];
      }
      
      // Ensure mental health indicators exist
      if (!output.mentalHealthIndicators) {
        output.mentalHealthIndicators = {
          stressPatterns: "Analysis pending",
          sleepQuality: "Assessment needed",
          activityConsistency: "Evaluation required",
          overallTrend: "Monitoring in progress"
        };
      }
    }
    
    return output!;
  }
);