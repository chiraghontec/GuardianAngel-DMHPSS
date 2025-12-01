import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  TextInput,
  Alert,
  Dimensions,
} from 'react-native';
import { LineChart } from 'react-native-chart-kit';
import { MaterialIcons } from '@expo/vector-icons';
import { HealthData } from '../types';
import apiService from '../services/apiService';

const { width: screenWidth } = Dimensions.get('window');

interface HealthMetric {
  id: string;
  label: string;
  value: number;
  unit: string;
  icon: string;
  color: string;
  min: number;
  max: number;
}

const HealthTrackingScreen: React.FC = () => {
  const [healthData, setHealthData] = useState<HealthData[]>([]);
  const [loading, setLoading] = useState(true);
  const [studentId] = useState('student_demo_123'); // In real app, get from auth context

  const [metrics, setMetrics] = useState<HealthMetric[]>([
    {
      id: 'heartRate',
      label: 'Heart Rate',
      value: 72,
      unit: 'bpm',
      icon: 'favorite',
      color: '#DC3545',
      min: 60,
      max: 100,
    },
    {
      id: 'stressLevel',
      label: 'Stress Level',
      value: 4,
      unit: '/10',
      icon: 'psychology',
      color: '#FFC107',
      min: 1,
      max: 10,
    },
    {
      id: 'activityLevel',
      label: 'Activity Level',
      value: 7,
      unit: '/10',
      icon: 'directions-walk',
      color: '#28A745',
      min: 1,
      max: 10,
    },
    {
      id: 'moodScore',
      label: 'Mood Score',
      value: 8,
      unit: '/10',
      icon: 'sentiment-satisfied',
      color: '#007BFF',
      min: 1,
      max: 10,
    },
  ]);

  const [notes, setNotes] = useState('');

  useEffect(() => {
    loadHealthData();
  }, []);

  const loadHealthData = async () => {
    try {
      setLoading(true);
      const endDate = new Date().toISOString().split('T')[0];
      const startDate = new Date(Date.now() - 7 * 24 * 60 * 60 * 1000)
        .toISOString().split('T')[0];

      const response = await apiService.getHealthData(studentId, startDate, endDate);
      if (response.success && response.data) {
        setHealthData(response.data);
      }
    } catch (error) {
      console.error('Failed to load health data:', error);
      Alert.alert('Error', 'Failed to load health data');
    } finally {
      setLoading(false);
    }
  };

  const updateMetric = (id: string, value: number) => {
    setMetrics(prev => prev.map(metric => 
      metric.id === id ? { ...metric, value } : metric
    ));
  };

  const recordHealthData = async () => {
    try {
      const data = {
        studentId,
        heartRate: metrics.find(m => m.id === 'heartRate')?.value,
        stressLevel: metrics.find(m => m.id === 'stressLevel')?.value,
        activityLevel: metrics.find(m => m.id === 'activityLevel')?.value,
        moodScore: metrics.find(m => m.id === 'moodScore')?.value,
        notes: notes.trim() || undefined,
      };

      const response = await apiService.recordHealthData(data);
      if (response.success) {
        Alert.alert('Success', 'Health data recorded successfully');
        setNotes('');
        loadHealthData(); // Refresh the data
      } else {
        Alert.alert('Error', response.error || 'Failed to record health data');
      }
    } catch (error) {
      console.error('Failed to record health data:', error);
      Alert.alert('Error', 'Failed to record health data');
    }
  };

  const getMetricStatus = (metric: HealthMetric) => {
    const percentage = (metric.value - metric.min) / (metric.max - metric.min);
    if (metric.id === 'stressLevel') {
      // For stress, lower is better
      return percentage < 0.3 ? 'good' : percentage < 0.7 ? 'warning' : 'danger';
    } else {
      // For others, higher is generally better
      return percentage > 0.7 ? 'good' : percentage > 0.3 ? 'warning' : 'danger';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'good': return '#28A745';
      case 'warning': return '#FFC107';
      case 'danger': return '#DC3545';
      default: return '#6C757D';
    }
  };

  const renderMetricCard = (metric: HealthMetric) => {
    const status = getMetricStatus(metric);
    
    return (
      <View key={metric.id} style={styles.metricCard}>
        <View style={styles.metricHeader}>
          <MaterialIcons name={metric.icon as any} size={24} color={metric.color} />
          <Text style={styles.metricLabel}>{metric.label}</Text>
        </View>
        
        <View style={styles.metricValue}>
          <Text style={[styles.valueText, { color: metric.color }]}>
            {metric.value}{metric.unit}
          </Text>
          <MaterialIcons
            name={
              status === 'good' ? 'check-circle' :
              status === 'warning' ? 'warning' : 'error'
            }
            size={20}
            color={getStatusColor(status)}
          />
        </View>

        <View style={styles.sliderContainer}>
          <Text style={styles.sliderLabel}>{metric.min}</Text>
          <View style={styles.slider}>
            <View style={[styles.sliderTrack, { backgroundColor: '#e9ecef' }]} />
            <View 
              style={[
                styles.sliderFill, 
                { 
                  width: `${((metric.value - metric.min) / (metric.max - metric.min)) * 100}%`,
                  backgroundColor: metric.color 
                }
              ]} 
            />
            <TouchableOpacity
              style={[
                styles.sliderThumb,
                { 
                  left: `${((metric.value - metric.min) / (metric.max - metric.min)) * 100}%`,
                  backgroundColor: metric.color 
                }
              ]}
              onPress={() => {
                // In a real app, you'd implement a proper slider here
                Alert.prompt(
                  `Update ${metric.label}`,
                  `Enter value (${metric.min}-${metric.max}):`,
                  [
                    { text: 'Cancel', style: 'cancel' },
                    {
                      text: 'Update',
                      onPress: (text: string | undefined) => {
                        const value = parseFloat(text || '0');
                        if (value >= metric.min && value <= metric.max) {
                          updateMetric(metric.id, value);
                        } else {
                          Alert.alert('Error', `Value must be between ${metric.min} and ${metric.max}`);
                        }
                      },
                    },
                  ],
                  'plain-text',
                  metric.value.toString()
                );
              }}
            />
          </View>
          <Text style={styles.sliderLabel}>{metric.max}</Text>
        </View>
      </View>
    );
  };

  const renderChart = () => {
    if (healthData.length === 0) return null;

    const chartData = {
      labels: healthData.slice(-7).map(data => 
        new Date(data.timestamp).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
      ),
      datasets: [
        {
          data: healthData.slice(-7).map(data => data.heartRate || 0),
          color: (opacity = 1) => `rgba(220, 53, 69, ${opacity})`,
          strokeWidth: 2,
        },
        {
          data: healthData.slice(-7).map(data => (data.stressLevel || 0) * 10), // Scale for visibility
          color: (opacity = 1) => `rgba(255, 193, 7, ${opacity})`,
          strokeWidth: 2,
        },
        {
          data: healthData.slice(-7).map(data => (data.moodScore || 0) * 10), // Scale for visibility
          color: (opacity = 1) => `rgba(0, 123, 255, ${opacity})`,
          strokeWidth: 2,
        },
      ],
    };

    const chartConfig = {
      backgroundGradientFrom: '#ffffff',
      backgroundGradientTo: '#ffffff',
      color: (opacity = 1) => `rgba(0, 0, 0, ${opacity})`,
      strokeWidth: 2,
      barPercentage: 0.5,
      useShadowColorFromDataset: false,
    };

    return (
      <View style={styles.chartContainer}>
        <Text style={styles.chartTitle}>Health Trends (7 Days)</Text>
        <LineChart
          data={chartData}
          width={screenWidth - 32}
          height={220}
          chartConfig={chartConfig}
          bezier
          style={styles.chart}
        />
        <View style={styles.legend}>
          <View style={styles.legendItem}>
            <View style={[styles.legendColor, { backgroundColor: '#DC3545' }]} />
            <Text style={styles.legendText}>Heart Rate</Text>
          </View>
          <View style={styles.legendItem}>
            <View style={[styles.legendColor, { backgroundColor: '#FFC107' }]} />
            <Text style={styles.legendText}>Stress Level (x10)</Text>
          </View>
          <View style={styles.legendItem}>
            <View style={[styles.legendColor, { backgroundColor: '#007BFF' }]} />
            <Text style={styles.legendText}>Mood Score (x10)</Text>
          </View>
        </View>
      </View>
    );
  };

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Health Tracking</Text>
        <Text style={styles.subtitle}>Monitor your mental and physical wellbeing</Text>
      </View>

      <View style={styles.metricsContainer}>
        {metrics.map(renderMetricCard)}
      </View>

      <View style={styles.notesContainer}>
        <Text style={styles.notesLabel}>Additional Notes</Text>
        <TextInput
          style={styles.notesInput}
          multiline
          numberOfLines={4}
          placeholder="How are you feeling today? Any specific concerns?"
          value={notes}
          onChangeText={setNotes}
        />
      </View>

      <TouchableOpacity style={styles.recordButton} onPress={recordHealthData}>
        <MaterialIcons name="save" size={24} color="white" />
        <Text style={styles.recordButtonText}>Record Health Data</Text>
      </TouchableOpacity>

      {renderChart()}

      <View style={styles.tipsContainer}>
        <Text style={styles.tipsTitle}>Health Tips</Text>
        <View style={styles.tip}>
          <MaterialIcons name="lightbulb" size={20} color="#FFC107" />
          <Text style={styles.tipText}>
            Take breaks every hour to reduce stress and maintain focus
          </Text>
        </View>
        <View style={styles.tip}>
          <MaterialIcons name="lightbulb" size={20} color="#FFC107" />
          <Text style={styles.tipText}>
            Practice deep breathing exercises when feeling overwhelmed
          </Text>
        </View>
        <View style={styles.tip}>
          <MaterialIcons name="lightbulb" size={20} color="#FFC107" />
          <Text style={styles.tipText}>
            Regular physical activity can improve both mood and stress levels
          </Text>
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
  },
  metricCard: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  metricHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  metricLabel: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#212529',
    marginLeft: 8,
  },
  metricValue: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginBottom: 16,
  },
  valueText: {
    fontSize: 32,
    fontWeight: 'bold',
  },
  sliderContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  sliderLabel: {
    fontSize: 12,
    color: '#6c757d',
    width: 30,
    textAlign: 'center',
  },
  slider: {
    flex: 1,
    height: 20,
    marginHorizontal: 8,
    position: 'relative',
  },
  sliderTrack: {
    height: 4,
    borderRadius: 2,
    position: 'absolute',
    top: 8,
    left: 0,
    right: 0,
  },
  sliderFill: {
    height: 4,
    borderRadius: 2,
    position: 'absolute',
    top: 8,
    left: 0,
  },
  sliderThumb: {
    width: 20,
    height: 20,
    borderRadius: 10,
    position: 'absolute',
    top: 0,
    marginLeft: -10,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.3,
    shadowRadius: 4,
    elevation: 4,
  },
  notesContainer: {
    padding: 16,
  },
  notesLabel: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#212529',
    marginBottom: 8,
  },
  notesInput: {
    backgroundColor: '#fff',
    borderRadius: 8,
    padding: 12,
    borderWidth: 1,
    borderColor: '#dee2e6',
    fontSize: 14,
    textAlignVertical: 'top',
  },
  recordButton: {
    backgroundColor: '#007BFF',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    margin: 16,
    padding: 16,
    borderRadius: 8,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  recordButtonText: {
    color: 'white',
    fontSize: 16,
    fontWeight: 'bold',
    marginLeft: 8,
  },
  chartContainer: {
    padding: 16,
  },
  chartTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#212529',
    marginBottom: 12,
  },
  chart: {
    marginVertical: 8,
    borderRadius: 16,
  },
  legend: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    marginTop: 12,
  },
  legendItem: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  legendColor: {
    width: 12,
    height: 12,
    borderRadius: 6,
    marginRight: 4,
  },
  legendText: {
    fontSize: 12,
    color: '#6c757d',
  },
  tipsContainer: {
    padding: 16,
    marginBottom: 20,
  },
  tipsTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#212529',
    marginBottom: 12,
  },
  tip: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    backgroundColor: '#fff',
    padding: 12,
    borderRadius: 8,
    marginBottom: 8,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
  },
  tipText: {
    fontSize: 14,
    color: '#212529',
    marginLeft: 8,
    flex: 1,
  },
});

export default HealthTrackingScreen;