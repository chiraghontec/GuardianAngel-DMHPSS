'use client';

import React, { useState, useRef, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Send, 
  Bot, 
  User, 
  Heart, 
  Activity, 
  Moon,
  AlertTriangle,
  Loader2,
  RefreshCw
} from 'lucide-react';
import { backendApi, ChatResponse } from '@/lib/backend-api';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  metadata?: {
    healthInsights?: any;
    triggers?: any;
    recommendations?: any[];
    interventionLevel?: string;
  };
}

export default function GuardianChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [userId] = useState('web-user-' + Math.random().toString(36).substr(2, 9));
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    // Add welcome message
    setMessages([{
      id: '0',
      role: 'assistant',
      content: "Hi! I'm your Guardian Angel AI assistant. I'm here to support your mental wellbeing. How are you feeling today?",
      timestamp: new Date(),
    }]);
  }, []);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);
    setError(null);

    try {
      const response: ChatResponse = await backendApi.chat(input, userId);

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.response.text,
        timestamp: new Date(),
        metadata: {
          healthInsights: response.context?.health_insights,
          triggers: response.context?.conversation_analysis?.triggers_detected,
          recommendations: response.response.recommendations,
          interventionLevel: response.metadata?.intervention_level,
        },
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to send message');
      console.error('Chat error:', err);
    } finally {
      setLoading(false);
    }
  };

  const getInterventionColor = (level?: string) => {
    switch (level) {
      case 'low': return 'bg-green-100 text-green-800';
      case 'medium': return 'bg-yellow-100 text-yellow-800';
      case 'high': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <Card className="h-[600px] flex flex-col">
      <CardHeader className="pb-3">
        <CardTitle className="flex items-center gap-2">
          <Bot className="h-5 w-5 text-primary" />
          Guardian Angel Chat
          <Badge variant="outline" className="ml-auto">
            AI Powered
          </Badge>
        </CardTitle>
      </CardHeader>
      
      <CardContent className="flex-1 flex flex-col p-0">
        {error && (
          <Alert variant="destructive" className="mx-4 mb-2">
            <AlertTriangle className="h-4 w-4" />
            <AlertDescription>{error}</AlertDescription>
          </Alert>
        )}

        <ScrollArea className="flex-1 px-4" ref={scrollRef}>
          <div className="space-y-4 py-4">
            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-[80%] rounded-lg p-3 ${
                    message.role === 'user'
                      ? 'bg-primary text-primary-foreground'
                      : 'bg-muted'
                  }`}
                >
                  <div className="flex items-center gap-2 mb-1">
                    {message.role === 'user' ? (
                      <User className="h-4 w-4" />
                    ) : (
                      <Bot className="h-4 w-4" />
                    )}
                    <span className="text-xs opacity-70">
                      {message.timestamp.toLocaleTimeString()}
                    </span>
                    {message.metadata?.interventionLevel && (
                      <Badge className={getInterventionColor(message.metadata.interventionLevel)}>
                        {message.metadata.interventionLevel}
                      </Badge>
                    )}
                  </div>
                  
                  <p className="text-sm whitespace-pre-wrap">{message.content}</p>

                  {/* Health Insights Summary */}
                  {message.metadata?.healthInsights?.health_assessment && (
                    <div className="mt-3 pt-3 border-t border-border/50">
                      <p className="text-xs font-medium mb-2">Health Insights:</p>
                      <div className="flex gap-2 flex-wrap">
                        {message.metadata.healthInsights.sleep_data && (
                          <Badge variant="outline" className="text-xs">
                            <Moon className="h-3 w-3 mr-1" />
                            Sleep: {message.metadata.healthInsights.sleep_data.avg_duration?.toFixed(1)}h avg
                          </Badge>
                        )}
                        {message.metadata.healthInsights.activity_data && (
                          <Badge variant="outline" className="text-xs">
                            <Activity className="h-3 w-3 mr-1" />
                            Steps: {Math.round(message.metadata.healthInsights.activity_data.avg_steps)}
                          </Badge>
                        )}
                        {message.metadata.healthInsights.heart_rate_data && (
                          <Badge variant="outline" className="text-xs">
                            <Heart className="h-3 w-3 mr-1" />
                            HR: {Math.round(message.metadata.healthInsights.heart_rate_data.avg_resting_hr)} bpm
                          </Badge>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Triggers Detected */}
                  {message.metadata?.triggers && message.metadata.triggers.length > 0 && (
                    <div className="mt-3 pt-3 border-t border-border/50">
                      <p className="text-xs font-medium mb-2 flex items-center gap-1">
                        <AlertTriangle className="h-3 w-3" />
                        Triggers Detected:
                      </p>
                      <div className="flex gap-1 flex-wrap">
                        {message.metadata.triggers.map((trigger: any, idx: number) => (
                          <Badge key={idx} variant="destructive" className="text-xs">
                            {trigger.category}: {trigger.words?.join(', ')}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Recommendations */}
                  {message.metadata?.recommendations && message.metadata.recommendations.length > 0 && (
                    <div className="mt-3 pt-3 border-t border-border/50">
                      <p className="text-xs font-medium mb-2">Recommendations:</p>
                      <ul className="text-xs space-y-1">
                        {message.metadata.recommendations.map((rec: any, idx: number) => (
                          <li key={idx} className="flex items-start gap-1">
                            <span className="text-primary">•</span>
                            <span>{rec.description || rec.title}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
            ))}
            
            {loading && (
              <div className="flex justify-start">
                <div className="bg-muted rounded-lg p-3">
                  <Loader2 className="h-4 w-4 animate-spin" />
                </div>
              </div>
            )}
          </div>
        </ScrollArea>

        <div className="p-4 border-t">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
            className="flex gap-2"
          >
            <Input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="How are you feeling today?"
              disabled={loading}
              className="flex-1"
            />
            <Button type="submit" disabled={loading || !input.trim()}>
              {loading ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : (
                <Send className="h-4 w-4" />
              )}
            </Button>
          </form>
        </div>
      </CardContent>
    </Card>
  );
}
