import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  RefreshControl,
  Alert as RNAlert,
} from 'react-native';
import { MaterialIcons } from '@expo/vector-icons';
import { Alert } from '../types';
import apiService from '../services/apiService';

const AlertsScreen: React.FC = () => {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const loadAlerts = async () => {
    try {
      setLoading(true);
      const response = await apiService.getAlerts();
      if (response.success && response.data) {
        setAlerts(response.data);
      }
    } catch (error) {
      console.error('Failed to load alerts:', error);
      RNAlert.alert('Error', 'Failed to load alerts');
    } finally {
      setLoading(false);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadAlerts();
    setRefreshing(false);
  };

  const markAsRead = async (alertId: string) => {
    try {
      const response = await apiService.markAlertAsRead(alertId);
      if (response.success) {
        setAlerts(prev => prev.map(alert => 
          alert.id === alertId ? { ...alert, isRead: true } : alert
        ));
      }
    } catch (error) {
      console.error('Failed to mark alert as read:', error);
    }
  };

  const dismissAlert = async (alertId: string) => {
    try {
      const response = await apiService.dismissAlert(alertId);
      if (response.success) {
        setAlerts(prev => prev.filter(alert => alert.id !== alertId));
      }
    } catch (error) {
      console.error('Failed to dismiss alert:', error);
    }
  };

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'critical': return '#DC3545';
      case 'high': return '#FD7E14';
      case 'medium': return '#FFC107';
      case 'low': return '#6C757D';
      default: return '#6C757D';
    }
  };

  const getPriorityIcon = (priority: string) => {
    switch (priority) {
      case 'critical': return 'error';
      case 'high': return 'warning';
      case 'medium': return 'info';
      case 'low': return 'circle';
      default: return 'circle';
    }
  };

  const renderAlertItem = (alert: Alert) => (
    <TouchableOpacity
      key={alert.id}
      style={[styles.alertItem, !alert.isRead && styles.unreadAlert]}
      onPress={() => !alert.isRead && markAsRead(alert.id)}
    >
      <View style={styles.alertHeader}>
        <View style={styles.alertInfo}>
          <MaterialIcons
            name={getPriorityIcon(alert.priority) as any}
            size={24}
            color={getPriorityColor(alert.priority)}
          />
          <View style={styles.alertText}>
            <Text style={styles.alertType}>
              {alert.type.replace(/_/g, ' ').toUpperCase()}
            </Text>
            <Text style={styles.alertTime}>
              {new Date(alert.timestamp).toLocaleString()}
            </Text>
          </View>
        </View>
        <TouchableOpacity
          style={styles.dismissButton}
          onPress={() => dismissAlert(alert.id)}
        >
          <MaterialIcons name="close" size={20} color="#6C757D" />
        </TouchableOpacity>
      </View>
      
      <Text style={styles.alertMessage}>{alert.message}</Text>
      
      {alert.actions && alert.actions.length > 0 && (
        <View style={styles.actionsContainer}>
          <Text style={styles.actionsTitle}>Actions:</Text>
          {alert.actions.map((action, index) => (
            <View key={index} style={styles.actionItem}>
              <MaterialIcons
                name={
                  action.status === 'completed' ? 'check-circle' :
                  action.status === 'in_progress' ? 'hourglass-empty' : 'radio-button-unchecked'
                }
                size={16}
                color={
                  action.status === 'completed' ? '#28A745' :
                  action.status === 'in_progress' ? '#FFC107' : '#6C757D'
                }
              />
              <Text style={styles.actionText}>
                {action.type.replace(/_/g, ' ')}
                {action.assignedTo && ` (${action.assignedTo})`}
              </Text>
            </View>
          ))}
        </View>
      )}

      {!alert.isRead && <View style={styles.unreadIndicator} />}
    </TouchableOpacity>
  );

  useEffect(() => {
    loadAlerts();
  }, []);

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <Text>Loading alerts...</Text>
      </View>
    );
  }

  const unreadCount = alerts.filter(alert => !alert.isRead).length;
  const criticalAlerts = alerts.filter(alert => alert.priority === 'critical');
  const highAlerts = alerts.filter(alert => alert.priority === 'high');

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Alerts & Notifications</Text>
        <View style={styles.headerStats}>
          <View style={styles.statItem}>
            <Text style={styles.statValue}>{unreadCount}</Text>
            <Text style={styles.statLabel}>Unread</Text>
          </View>
          <View style={styles.statItem}>
            <Text style={[styles.statValue, { color: '#DC3545' }]}>
              {criticalAlerts.length}
            </Text>
            <Text style={styles.statLabel}>Critical</Text>
          </View>
          <View style={styles.statItem}>
            <Text style={[styles.statValue, { color: '#FD7E14' }]}>
              {highAlerts.length}
            </Text>
            <Text style={styles.statLabel}>High</Text>
          </View>
        </View>
      </View>

      <ScrollView
        style={styles.alertsList}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
      >
        {alerts.length > 0 ? (
          alerts.map(renderAlertItem)
        ) : (
          <View style={styles.emptyContainer}>
            <MaterialIcons name="notifications-none" size={64} color="#6C757D" />
            <Text style={styles.emptyText}>No alerts</Text>
            <Text style={styles.emptySubtext}>
              You're all caught up! New alerts will appear here.
            </Text>
          </View>
        )}
      </ScrollView>

      {/* Quick Filter */}
      <View style={styles.filterContainer}>
        <TouchableOpacity style={styles.filterButton}>
          <MaterialIcons name="filter-list" size={20} color="#007BFF" />
          <Text style={styles.filterText}>All Alerts</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.filterButton}>
          <MaterialIcons name="error" size={20} color="#DC3545" />
          <Text style={styles.filterText}>Critical Only</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.filterButton}>
          <MaterialIcons name="mark-email-unread" size={20} color="#FFC107" />
          <Text style={styles.filterText}>Unread</Text>
        </TouchableOpacity>
      </View>
    </View>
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
    marginBottom: 12,
  },
  headerStats: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  statItem: {
    alignItems: 'center',
  },
  statValue: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#007BFF',
  },
  statLabel: {
    fontSize: 12,
    color: '#6c757d',
  },
  alertsList: {
    flex: 1,
    padding: 16,
  },
  alertItem: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
    position: 'relative',
  },
  unreadAlert: {
    borderLeftWidth: 4,
    borderLeftColor: '#007BFF',
  },
  alertHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 8,
  },
  alertInfo: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    flex: 1,
  },
  alertText: {
    marginLeft: 12,
    flex: 1,
  },
  alertType: {
    fontSize: 14,
    fontWeight: 'bold',
    color: '#212529',
  },
  alertTime: {
    fontSize: 12,
    color: '#6c757d',
    marginTop: 2,
  },
  dismissButton: {
    padding: 4,
  },
  alertMessage: {
    fontSize: 14,
    color: '#212529',
    lineHeight: 20,
    marginBottom: 8,
  },
  actionsContainer: {
    marginTop: 8,
    padding: 8,
    backgroundColor: '#f8f9fa',
    borderRadius: 6,
  },
  actionsTitle: {
    fontSize: 12,
    fontWeight: 'bold',
    color: '#6c757d',
    marginBottom: 4,
  },
  actionItem: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 2,
  },
  actionText: {
    fontSize: 12,
    color: '#212529',
    marginLeft: 6,
  },
  unreadIndicator: {
    position: 'absolute',
    top: 12,
    right: 12,
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: '#007BFF',
  },
  emptyContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 60,
  },
  emptyText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#6c757d',
    marginTop: 16,
  },
  emptySubtext: {
    fontSize: 14,
    color: '#6c757d',
    textAlign: 'center',
    marginTop: 8,
    paddingHorizontal: 40,
  },
  filterContainer: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    padding: 16,
    backgroundColor: '#fff',
    borderTopWidth: 1,
    borderTopColor: '#e9ecef',
  },
  filterButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 8,
    paddingHorizontal: 12,
    borderRadius: 20,
    backgroundColor: '#f8f9fa',
  },
  filterText: {
    fontSize: 12,
    color: '#007BFF',
    marginLeft: 4,
    fontWeight: '500',
  },
});

export default AlertsScreen;