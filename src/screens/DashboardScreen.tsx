import React, { useEffect, useState } from 'react';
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
import { LineChart, BarChart } from 'react-native-chart-kit';
import { MaterialIcons } from '@expo/vector-icons';
import { DashboardMetrics, Alert as AlertType } from '../types';
import apiService from '../services/apiService';

const { width: screenWidth } = Dimensions.get('window');

interface MetricCardProps {
  title: string;
  value: string;
  icon: string;
  color: string;
  onPress?: () => void;
}

const MetricCard: React.FC<MetricCardProps> = ({ title, value, icon, color, onPress }) => (
  <TouchableOpacity style={[styles.metricCard, { borderLeftColor: color }]} onPress={onPress}>
    <View style={styles.metricCardContent}>
      <MaterialIcons name={icon as any} size={24} color={color} />
      <View style={styles.metricText}>
        <Text style={styles.metricValue}>{value}</Text>
        <Text style={styles.metricTitle}>{title}</Text>
      </View>
    </View>
  </TouchableOpacity>
);

const DashboardScreen: React.FC = () => {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [alerts, setAlerts] = useState<AlertType[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      
      // Load metrics
      const metricsResponse = await apiService.getDashboardMetrics('30d');
      if (metricsResponse.success && metricsResponse.data) {
        setMetrics(metricsResponse.data);
      }

      // Load recent alerts
      const alertsResponse = await apiService.getAlerts();
      if (alertsResponse.success && alertsResponse.data) {
        setAlerts(alertsResponse.data.slice(0, 5)); // Show only recent 5 alerts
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

  useEffect(() => {
    loadDashboardData();
  }, []);

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <Text>Loading dashboard...</Text>
      </View>
    );
  }

  const chartConfig = {
    backgroundGradientFrom: '#ffffff',
    backgroundGradientTo: '#ffffff',
    color: (opacity = 1) => `rgba(79, 172, 254, ${opacity})`,
    strokeWidth: 2,
    barPercentage: 0.5,
    useShadowColorFromDataset: false,
  };

  const trendsData = metrics?.trendsData || [];
  const lineData = {
    labels: trendsData.slice(-7).map(item => 
      new Date(item.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
    ),
    datasets: [
      {
        data: trendsData.slice(-7).map(item => item.incidents),
        color: (opacity = 1) => `rgba(220, 53, 69, ${opacity})`,
        strokeWidth: 2,
      },
    ],
  };

  const stressData = {
    labels: trendsData.slice(-7).map(item => 
      new Date(item.date).toLocaleDateString('en-US', { weekday: 'short' })
    ),
    datasets: [
      {
        data: trendsData.slice(-7).map(item => item.stressLevel * 10), // Scale for visibility
      },
    ],
  };

  return (
    <ScrollView
      style={styles.container}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
    >
      <View style={styles.header}>
        <Text style={styles.title}>Guardian Angel Dashboard</Text>
        <Text style={styles.subtitle}>Mental Health & Safety Monitoring</Text>
      </View>

      {/* Metrics Cards */}
      <View style={styles.metricsContainer}>
        <MetricCard
          title="Total Students"
          value={metrics?.totalStudents?.toString() || '0'}
          icon="people"
          color="#4FACFE"
        />
        <MetricCard
          title="Active Incidents"
          value={metrics?.activeIncidents?.toString() || '0'}
          icon="warning"
          color="#FF6B6B"
        />
        <MetricCard
          title="Resolved Today"
          value={metrics?.resolvedIncidents?.toString() || '0'}
          icon="check-circle"
          color="#4ECB71"
        />
        <MetricCard
          title="Alerts Sent"
          value={metrics?.alertsSentToday?.toString() || '0'}
          icon="notifications"
          color="#FFB946"
        />
      </View>

      {/* Health Metrics */}
      <View style={styles.healthMetrics}>
        <Text style={styles.sectionTitle}>Health Overview</Text>
        <View style={styles.healthCards}>
          <View style={styles.healthCard}>
            <Text style={styles.healthValue}>
              {metrics?.avgStressLevel?.toFixed(1) || '0.0'}
            </Text>
            <Text style={styles.healthLabel}>Avg Stress Level</Text>
            <MaterialIcons
              name="favorite"
              size={20}
              color={
                (metrics?.avgStressLevel || 0) > 7 ? '#FF6B6B' :
                (metrics?.avgStressLevel || 0) > 4 ? '#FFB946' : '#4ECB71'
              }
            />
          </View>
          <View style={styles.healthCard}>
            <Text style={styles.healthValue}>
              {metrics?.avgMoodScore?.toFixed(1) || '0.0'}
            </Text>
            <Text style={styles.healthLabel}>Avg Mood Score</Text>
            <MaterialIcons
              name="sentiment-satisfied"
              size={20}
              color={
                (metrics?.avgMoodScore || 0) > 7 ? '#4ECB71' :
                (metrics?.avgMoodScore || 0) > 4 ? '#FFB946' : '#FF6B6B'
              }
            />
          </View>
        </View>
      </View>

      {/* Charts */}
      {trendsData.length > 0 && (
        <View style={styles.chartsContainer}>
          <Text style={styles.sectionTitle}>Incident Trends (7 Days)</Text>
          <LineChart
            data={lineData}
            width={screenWidth - 32}
            height={220}
            chartConfig={chartConfig}
            bezier
            style={styles.chart}
          />

          <Text style={styles.sectionTitle}>Stress Levels (7 Days)</Text>
          <BarChart
            data={stressData}
            width={screenWidth - 32}
            height={220}
            chartConfig={chartConfig}
            yAxisLabel=""
            yAxisSuffix=""
            style={styles.chart}
          />
        </View>
      )}

      {/* Recent Alerts */}
      <View style={styles.alertsContainer}>
        <Text style={styles.sectionTitle}>Recent Alerts</Text>
        {alerts.length > 0 ? (
          alerts.map((alert) => (
            <View key={alert.id} style={styles.alertItem}>
              <View style={styles.alertHeader}>
                <MaterialIcons
                  name={
                    alert.priority === 'critical' ? 'error' :
                    alert.priority === 'high' ? 'warning' :
                    alert.priority === 'medium' ? 'info' : 'circle'
                  }
                  size={20}
                  color={
                    alert.priority === 'critical' ? '#DC3545' :
                    alert.priority === 'high' ? '#FD7E14' :
                    alert.priority === 'medium' ? '#FFC107' : '#6C757D'
                  }
                />
                <Text style={styles.alertTime}>
                  {new Date(alert.timestamp).toLocaleTimeString()}
                </Text>
              </View>
              <Text style={styles.alertMessage}>{alert.message}</Text>
              <Text style={styles.alertType}>{alert.type.replace('_', ' ').toUpperCase()}</Text>
            </View>
          ))
        ) : (
          <Text style={styles.noAlertsText}>No recent alerts</Text>
        )}
      </View>

      {/* Quick Actions */}
      <View style={styles.quickActions}>
        <Text style={styles.sectionTitle}>Quick Actions</Text>
        <View style={styles.actionButtons}>
          <TouchableOpacity style={[styles.actionButton, { backgroundColor: '#4FACFE' }]}>
            <MaterialIcons name="mic" size={24} color="white" />
            <Text style={styles.actionButtonText}>Record Audio</Text>
          </TouchableOpacity>
          <TouchableOpacity style={[styles.actionButton, { backgroundColor: '#4ECB71' }]}>
            <MaterialIcons name="add" size={24} color="white" />
            <Text style={styles.actionButtonText}>Add Student</Text>
          </TouchableOpacity>
          <TouchableOpacity style={[styles.actionButton, { backgroundColor: '#FFB946' }]}>
            <MaterialIcons name="analytics" size={24} color="white" />
            <Text style={styles.actionButtonText}>View Reports</Text>
          </TouchableOpacity>
        </View>
      </View>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8f9fa',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  header: {
    padding: 20,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#e9ecef',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#212529',
    marginBottom: 4,
  },
  subtitle: {
    fontSize: 14,
    color: '#6c757d',
  },
  metricsContainer: {
    padding: 16,
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'space-between',
  },
  metricCard: {
    backgroundColor: '#fff',
    borderRadius: 8,
    padding: 16,
    marginBottom: 12,
    width: '48%',
    borderLeftWidth: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  metricCardContent: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  metricText: {
    marginLeft: 12,
  },
  metricValue: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#212529',
  },
  metricTitle: {
    fontSize: 12,
    color: '#6c757d',
  },
  healthMetrics: {
    padding: 16,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#212529',
    marginBottom: 12,
  },
  healthCards: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  healthCard: {
    backgroundColor: '#fff',
    borderRadius: 8,
    padding: 16,
    width: '48%',
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  healthValue: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#212529',
  },
  healthLabel: {
    fontSize: 12,
    color: '#6c757d',
    marginVertical: 8,
  },
  chartsContainer: {
    padding: 16,
  },
  chart: {
    marginVertical: 8,
    borderRadius: 16,
  },
  alertsContainer: {
    padding: 16,
  },
  alertItem: {
    backgroundColor: '#fff',
    borderRadius: 8,
    padding: 12,
    marginBottom: 8,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
  },
  alertHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 4,
  },
  alertTime: {
    fontSize: 12,
    color: '#6c757d',
  },
  alertMessage: {
    fontSize: 14,
    color: '#212529',
    marginBottom: 4,
  },
  alertType: {
    fontSize: 10,
    color: '#6c757d',
    fontWeight: 'bold',
  },
  noAlertsText: {
    textAlign: 'center',
    color: '#6c757d',
    fontStyle: 'italic',
    padding: 20,
  },
  quickActions: {
    padding: 16,
    marginBottom: 20,
  },
  actionButtons: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  actionButton: {
    flex: 1,
    backgroundColor: '#007bff',
    borderRadius: 8,
    padding: 12,
    marginHorizontal: 4,
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  actionButtonText: {
    color: '#fff',
    fontSize: 12,
    fontWeight: 'bold',
    marginTop: 4,
  },
});

export default DashboardScreen;