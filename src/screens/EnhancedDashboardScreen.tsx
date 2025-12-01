import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  RefreshControl,
  Alert,
  Dimensions,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { LineChart, BarChart } from 'react-native-chart-kit';
import apiService from '../services/apiService';

const { width: screenWidth } = Dimensions.get('window');

interface DashboardMetrics {
  overview: {
    total_students: number;
    total_incidents: number;
    active_incidents: number;
    resolved_incidents: number;
    reports_generated: number;
    alerts_sent_today: number;
  };
  incident_breakdown: Record<string, number>;
  severity_distribution: Record<string, number>;
  response_metrics: {
    avg_response_time: string;
    resolution_rate: string;
    follow_up_completion: string;
  };
  system_health: {
    uptime: string;
    ai_accuracy: string;
    false_positive_rate: string;
  };
  trends: Array<{
    date: string;
    incidents: number;
    stress_level: number;
    mood_score: number;
  }>;
}

interface RecentAlert {
  alert_id: string;
  timestamp: string;
  type: string;
  priority: string;
  student_name: string;
  message: string;
  status: string;
}

const EnhancedDashboardScreen: React.FC = () => {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [recentAlerts, setRecentAlerts] = useState<RecentAlert[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      
      // Load enhanced metrics (using fetch directly since makeRequest is private)
      const metricsResponse = await fetch('http://localhost:8000/api/dashboard/enhanced-metrics');
      const metricsData = await metricsResponse.json();
      
      if (metricsData.success && metricsData.metrics) {
        setMetrics(metricsData.metrics);
      }

      // Load recent alerts
      const alertsResponse = await apiService.getAlerts();
      if (alertsResponse.success && alertsResponse.data) {
        // Map Alert[] to RecentAlert[]
        const mappedAlerts: RecentAlert[] = alertsResponse.data.slice(0, 5).map(alert => ({
          alert_id: alert.id,
          timestamp: alert.timestamp.toString(),
          type: alert.type,
          priority: alert.priority,
          student_name: `Student ${alert.studentId}`,
          message: alert.message,
          status: alert.isRead ? 'read' : 'new'
        }));
        setRecentAlerts(mappedAlerts);
      }

    } catch (error) {
      console.error('Failed to load dashboard data:', error);
      Alert.alert('Error', 'Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadDashboardData();
    setRefreshing(false);
  };

  const handleEmergencyTrigger = async () => {
    Alert.alert(
      'Emergency Protocol',
      'Trigger emergency response protocol?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Confirm',
          style: 'destructive',
          onPress: async () => {
            try {
              const response = await fetch('http://localhost:8000/api/emergency/trigger', {
                method: 'POST',
                headers: {
                  'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                  student_id: 'DEMO_STUDENT',
                  type: 'general',
                  location: 'Main Campus'
                })
              });

              const data = await response.json();
              if (data.success) {
                Alert.alert('Success', 'Emergency protocol activated');
              }
            } catch (error) {
              Alert.alert('Error', 'Failed to trigger emergency protocol');
            }
          }
        }
      ]
    );
  };

  const getPriorityColor = (priority: string): string => {
    switch (priority.toLowerCase()) {
      case 'critical': return '#FF4444';
      case 'high': return '#FF8800';
      case 'medium': return '#FFAA00';
      case 'low': return '#00AA00';
      default: return '#666666';
    }
  };

  const renderMetricCard = (title: string, value: string | number, icon: string, color: string) => (
    <View style={[styles.metricCard, { borderLeftColor: color }]}>
      <View style={styles.metricHeader}>
        <Ionicons name={icon as any} size={24} color={color} />
        <Text style={styles.metricTitle}>{title}</Text>
      </View>
      <Text style={[styles.metricValue, { color }]}>{value}</Text>
    </View>
  );

  const renderIncidentChart = () => {
    if (!metrics?.incident_breakdown) return null;

    const data = {
      labels: Object.keys(metrics.incident_breakdown).map(key => 
        key.charAt(0).toUpperCase() + key.slice(1)
      ),
      datasets: [{
        data: Object.values(metrics.incident_breakdown)
      }]
    };

    return (
      <View style={styles.chartContainer}>
        <Text style={styles.chartTitle}>Incident Breakdown</Text>
        <BarChart
          data={data}
          width={screenWidth - 40}
          height={220}
          yAxisLabel=""
          yAxisSuffix=""
          chartConfig={{
            backgroundColor: '#ffffff',
            backgroundGradientFrom: '#ffffff',
            backgroundGradientTo: '#ffffff',
            decimalPlaces: 0,
            color: (opacity = 1) => `rgba(54, 162, 235, ${opacity})`,
            style: {
              borderRadius: 16,
            },
          }}
          style={styles.chart}
        />
      </View>
    );
  };

  const renderTrendChart = () => {
    if (!metrics?.trends || metrics.trends.length === 0) return null;

    const data = {
      labels: metrics.trends.slice(-7).map(item => 
        new Date(item.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
      ),
      datasets: [
        {
          data: metrics.trends.slice(-7).map(item => item.incidents),
          color: (opacity = 1) => `rgba(255, 99, 132, ${opacity})`,
          strokeWidth: 2
        }
      ]
    };

    return (
      <View style={styles.chartContainer}>
        <Text style={styles.chartTitle}>Incident Trends (Last 7 Days)</Text>
        <LineChart
          data={data}
          width={screenWidth - 40}
          height={220}
          chartConfig={{
            backgroundColor: '#ffffff',
            backgroundGradientFrom: '#ffffff',
            backgroundGradientTo: '#ffffff',
            decimalPlaces: 0,
            color: (opacity = 1) => `rgba(255, 99, 132, ${opacity})`,
            style: {
              borderRadius: 16,
            },
          }}
          style={styles.chart}
        />
      </View>
    );
  };

  const renderRecentAlerts = () => (
    <View style={styles.alertsContainer}>
      <View style={styles.alertsHeader}>
        <Text style={styles.alertsTitle}>Recent Alerts</Text>
        <TouchableOpacity style={styles.viewAllButton}>
          <Text style={styles.viewAllText}>View All</Text>
        </TouchableOpacity>
      </View>
      
      {recentAlerts.length === 0 ? (
        <Text style={styles.noAlertsText}>No recent alerts</Text>
      ) : (
        recentAlerts.map((alert, index) => (
          <TouchableOpacity key={alert.alert_id} style={styles.alertItem}>
            <View style={styles.alertHeader}>
              <View style={styles.alertPriority}>
                <View 
                  style={[
                    styles.priorityDot, 
                    { backgroundColor: getPriorityColor(alert.priority) }
                  ]} 
                />
                <Text style={styles.alertType}>{alert.type.toUpperCase()}</Text>
              </View>
              <Text style={styles.alertTime}>
                {new Date(alert.timestamp).toLocaleTimeString('en-US', { 
                  hour: '2-digit', 
                  minute: '2-digit' 
                })}
              </Text>
            </View>
            
            <Text style={styles.alertStudent}>{alert.student_name}</Text>
            <Text style={styles.alertMessage} numberOfLines={2}>
              {alert.message}
            </Text>
            
            <View style={styles.alertActions}>
              <TouchableOpacity style={styles.acknowledgeButton}>
                <Text style={styles.acknowledgeText}>Acknowledge</Text>
              </TouchableOpacity>
              <TouchableOpacity style={styles.viewDetailsButton}>
                <Text style={styles.viewDetailsText}>View Details</Text>
              </TouchableOpacity>
            </View>
          </TouchableOpacity>
        ))
      )}
    </View>
  );

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <Text>Loading dashboard...</Text>
      </View>
    );
  }

  return (
    <ScrollView 
      style={styles.container}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
      }
    >
      {/* Header */}
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Guardian Angel Dashboard</Text>
        <TouchableOpacity 
          style={styles.emergencyButton}
          onPress={handleEmergencyTrigger}
        >
          <Ionicons name="warning" size={20} color="#ffffff" />
          <Text style={styles.emergencyText}>Emergency</Text>
        </TouchableOpacity>
      </View>

      {/* Overview Metrics */}
      {metrics?.overview && (
        <View style={styles.metricsGrid}>
          {renderMetricCard(
            'Total Students', 
            metrics.overview.total_students, 
            'people', 
            '#4CAF50'
          )}
          {renderMetricCard(
            'Active Incidents', 
            metrics.overview.active_incidents, 
            'alert-circle', 
            '#FF9800'
          )}
          {renderMetricCard(
            'Reports Generated', 
            metrics.overview.reports_generated, 
            'document-text', 
            '#2196F3'
          )}
          {renderMetricCard(
            'Alerts Today', 
            metrics.overview.alerts_sent_today, 
            'notifications', 
            '#9C27B0'
          )}
        </View>
      )}

      {/* System Health */}
      {metrics?.system_health && (
        <View style={styles.systemHealthContainer}>
          <Text style={styles.sectionTitle}>System Health</Text>
          <View style={styles.healthMetrics}>
            <View style={styles.healthItem}>
              <Text style={styles.healthLabel}>Uptime</Text>
              <Text style={styles.healthValue}>{metrics.system_health.uptime}</Text>
            </View>
            <View style={styles.healthItem}>
              <Text style={styles.healthLabel}>AI Accuracy</Text>
              <Text style={styles.healthValue}>{metrics.system_health.ai_accuracy}</Text>
            </View>
            <View style={styles.healthItem}>
              <Text style={styles.healthLabel}>False Positive Rate</Text>
              <Text style={styles.healthValue}>{metrics.system_health.false_positive_rate}</Text>
            </View>
          </View>
        </View>
      )}

      {/* Charts */}
      {renderIncidentChart()}
      {renderTrendChart()}

      {/* Recent Alerts */}
      {renderRecentAlerts()}

      {/* Quick Actions */}
      <View style={styles.quickActionsContainer}>
        <Text style={styles.sectionTitle}>Quick Actions</Text>
        <View style={styles.quickActions}>
          <TouchableOpacity style={styles.actionButton}>
            <Ionicons name="document-text" size={24} color="#2196F3" />
            <Text style={styles.actionText}>Generate Report</Text>
          </TouchableOpacity>
          
          <TouchableOpacity style={styles.actionButton}>
            <Ionicons name="stats-chart" size={24} color="#4CAF50" />
            <Text style={styles.actionText}>View Analytics</Text>
          </TouchableOpacity>
          
          <TouchableOpacity style={styles.actionButton}>
            <Ionicons name="settings" size={24} color="#9C27B0" />
            <Text style={styles.actionText}>Settings</Text>
          </TouchableOpacity>
        </View>
      </View>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 20,
    backgroundColor: '#ffffff',
    borderBottomWidth: 1,
    borderBottomColor: '#e0e0e0',
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#333333',
  },
  emergencyButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#FF4444',
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 20,
  },
  emergencyText: {
    color: '#ffffff',
    marginLeft: 4,
    fontWeight: 'bold',
  },
  metricsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    padding: 10,
  },
  metricCard: {
    width: '48%',
    backgroundColor: '#ffffff',
    padding: 16,
    margin: '1%',
    borderRadius: 8,
    borderLeftWidth: 4,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  metricHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 8,
  },
  metricTitle: {
    fontSize: 14,
    color: '#666666',
    marginLeft: 8,
    flex: 1,
  },
  metricValue: {
    fontSize: 24,
    fontWeight: 'bold',
  },
  systemHealthContainer: {
    margin: 20,
    padding: 16,
    backgroundColor: '#ffffff',
    borderRadius: 8,
    elevation: 2,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333333',
    marginBottom: 12,
  },
  healthMetrics: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  healthItem: {
    alignItems: 'center',
  },
  healthLabel: {
    fontSize: 12,
    color: '#666666',
    marginBottom: 4,
  },
  healthValue: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#4CAF50',
  },
  chartContainer: {
    margin: 20,
    padding: 16,
    backgroundColor: '#ffffff',
    borderRadius: 8,
    elevation: 2,
  },
  chartTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333333',
    marginBottom: 12,
    textAlign: 'center',
  },
  chart: {
    borderRadius: 16,
  },
  alertsContainer: {
    margin: 20,
    padding: 16,
    backgroundColor: '#ffffff',
    borderRadius: 8,
    elevation: 2,
  },
  alertsHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  alertsTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333333',
  },
  viewAllButton: {
    paddingHorizontal: 12,
    paddingVertical: 4,
  },
  viewAllText: {
    color: '#2196F3',
    fontSize: 14,
  },
  noAlertsText: {
    textAlign: 'center',
    color: '#666666',
    fontStyle: 'italic',
    padding: 20,
  },
  alertItem: {
    borderLeftWidth: 4,
    borderLeftColor: '#FF9800',
    backgroundColor: '#f9f9f9',
    padding: 12,
    marginBottom: 8,
    borderRadius: 4,
  },
  alertHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 4,
  },
  alertPriority: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  priorityDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    marginRight: 6,
  },
  alertType: {
    fontSize: 12,
    fontWeight: 'bold',
    color: '#666666',
  },
  alertTime: {
    fontSize: 12,
    color: '#999999',
  },
  alertStudent: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#333333',
    marginBottom: 4,
  },
  alertMessage: {
    fontSize: 14,
    color: '#666666',
    marginBottom: 8,
  },
  alertActions: {
    flexDirection: 'row',
    justifyContent: 'flex-end',
  },
  acknowledgeButton: {
    backgroundColor: '#4CAF50',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 4,
    marginRight: 8,
  },
  acknowledgeText: {
    color: '#ffffff',
    fontSize: 12,
    fontWeight: 'bold',
  },
  viewDetailsButton: {
    backgroundColor: '#2196F3',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 4,
  },
  viewDetailsText: {
    color: '#ffffff',
    fontSize: 12,
    fontWeight: 'bold',
  },
  quickActionsContainer: {
    margin: 20,
    padding: 16,
    backgroundColor: '#ffffff',
    borderRadius: 8,
    elevation: 2,
  },
  quickActions: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  actionButton: {
    alignItems: 'center',
    padding: 12,
  },
  actionText: {
    fontSize: 12,
    color: '#333333',
    marginTop: 4,
    textAlign: 'center',
  },
});

export default EnhancedDashboardScreen;