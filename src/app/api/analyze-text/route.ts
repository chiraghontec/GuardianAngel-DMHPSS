import { NextRequest, NextResponse } from 'next/server';
import { analyzeTextContent } from '@/ai/flows/analyze-text-content';

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const { text } = body;
    
    if (!text || typeof text !== 'string') {
      return NextResponse.json(
        { error: 'Text content is required' }, 
        { status: 400 }
      );
    }
    
    if (text.length > 5000) {
      return NextResponse.json(
        { error: 'Text content is too long (max 5000 characters)' }, 
        { status: 400 }
      );
    }
    
    // Analyze text content using AI
    const analysis = await analyzeTextContent({ text });
    
    return NextResponse.json({
      success: true,
      analysis,
      metadata: {
        textLength: text.length,
        timestamp: new Date().toISOString(),
      },
    });
    
  } catch (error) {
    console.error('Error in text analysis API:', error);
    return NextResponse.json(
      { 
        error: 'Failed to analyze text content',
        details: error instanceof Error ? error.message : 'Unknown error'
      }, 
      { status: 500 }
    );
  }
}