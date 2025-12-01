import { NextRequest, NextResponse } from 'next/server';
import { analyzeHealthData } from '@/ai/flows/analyze-health-data';
import { readFileSync } from 'fs';
import { join } from 'path';

// Cache for health data to avoid repeated file reads
let cachedHealthData: any = null;
let cacheTimestamp: number = 0;
const CACHE_DURATION = 5 * 60 * 1000; // 5 minutes

async function getHealthVectorData() {
  const now = Date.now();
  
  // Return cached data if still valid
  if (cachedHealthData && (now - cacheTimestamp) < CACHE_DURATION) {
    return cachedHealthData;
  }
  
  try {
    // Read vectorized health data from backend
    const dataPath = join(process.cwd(), '..', 'Guardian-Angel', 'backend', 'vectorized_health_data.json');
    const rawData = readFileSync(dataPath, 'utf8');
    const data = JSON.parse(rawData);
    
    // Extract vectorized data and convert to format expected by AI
    const vectorizedData = data.vectorized_data || [];
    const healthVectors = vectorizedData.map((item: any) => ({
      date: item.date,
      health_score: item.health_score || 50,
      stress_level_mean: item.stress_level_mean || undefined,
      daily_steps: item.daily_steps || undefined,
      heart_rate_mean: item.heart_rate_mean || undefined,
      sleep_duration: item.sleep_duration || undefined,
      exercise_duration: item.exercise_duration || undefined,
      activity_level: item.activity_level || undefined,
    }));
    
    // Cache the data
    cachedHealthData = healthVectors;
    cacheTimestamp = now;
    
    return healthVectors;
  } catch (error) {
    console.error('Error reading health data:', error);
    // Return sample data for testing if file not found
    return [
      {
        date: "2025-09-15",
        health_score: 45.2,
        stress_level_mean: 34.8,
        daily_steps: 3397,
        heart_rate_mean: 72,
        sleep_duration: 7.5,
        exercise_duration: 30,
        activity_level: 0.6,
      },
      {
        date: "2025-09-14", 
        health_score: 42.1,
        stress_level_mean: 45.2,
        daily_steps: 2850,
        heart_rate_mean: 75,
        sleep_duration: 6.2,
        exercise_duration: 0,
        activity_level: 0.4,
      }
    ];
  }
}

export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url);
    const analysisType = searchParams.get('type') || 'comprehensive';
    const days = parseInt(searchParams.get('days') || '30');
    const userId = searchParams.get('userId') || 'demo-user';
    
    // Validate analysis type
    const validTypes = ['comprehensive', 'mental_health', 'anomaly_detection', 'recommendations'];
    if (!validTypes.includes(analysisType)) {
      return NextResponse.json({ error: 'Invalid analysis type' }, { status: 400 });
    }
    
    // Get health vector data
    const allHealthVectors = await getHealthVectorData();
    
    // Limit to requested days (most recent)
    const healthVectors = allHealthVectors.slice(-days);
    
    if (healthVectors.length === 0) {
      return NextResponse.json({ 
        error: 'No health data available',
        message: 'Please ensure Samsung Health data has been processed and vectorized'
      }, { status: 404 });
    }
    
    // Analyze health data using AI
    const analysis = await analyzeHealthData({
      healthVectors,
      analysisType: analysisType as any,
      userId,
    });
    
    return NextResponse.json({
      success: true,
      analysis,
      metadata: {
        dataPoints: healthVectors.length,
        dateRange: {
          start: healthVectors[0]?.date,
          end: healthVectors[healthVectors.length - 1]?.date,
        },
        analysisType,
        userId,
      },
    });
    
  } catch (error) {
    console.error('Error in health analysis API:', error);
    return NextResponse.json(
      { 
        error: 'Failed to analyze health data',
        details: error instanceof Error ? error.message : 'Unknown error'
      }, 
      { status: 500 }
    );
  }
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { healthVectors, analysisType = 'comprehensive', userId = 'demo-user' } = body;
    
    if (!healthVectors || !Array.isArray(healthVectors)) {
      return NextResponse.json(
        { error: 'healthVectors array is required' }, 
        { status: 400 }
      );
    }
    
    // Analyze health data using AI
    const analysis = await analyzeHealthData({
      healthVectors,
      analysisType,
      userId,
    });
    
    return NextResponse.json({
      success: true,
      analysis,
      metadata: {
        dataPoints: healthVectors.length,
        analysisType,
        userId,
      },
    });
    
  } catch (error) {
    console.error('Error in health analysis API (POST):', error);
    return NextResponse.json(
      { 
        error: 'Failed to analyze health data',
        details: error instanceof Error ? error.message : 'Unknown error'
      }, 
      { status: 500 }
    );
  }
}