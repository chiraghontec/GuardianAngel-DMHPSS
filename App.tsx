import React, { useState } from 'react';
import { StatusBar } from 'expo-status-bar';
import {
  StyleSheet,
  Text,
  View,
  TouchableOpacity,
} from 'react-native';
import { SafeAreaView, SafeAreaProvider } from 'react-native-safe-area-context';
import { MaterialIcons } from '@expo/vector-icons';

// Import our screens
import DashboardScreen from './src/screens/DashboardScreen';
import AudioRecordingScreen from './src/screens/AudioRecordingScreen';
import HealthTrackingScreen from './src/screens/HealthTrackingScreen';
import AlertsScreen from './src/screens/AlertsScreen';

type TabType = 'dashboard' | 'audio' | 'health' | 'alerts';

interface TabConfig {
  id: TabType;
  label: string;
  icon: string;
  component: React.ComponentType;
}

const tabs: TabConfig[] = [
  {
    id: 'dashboard',
    label: 'Dashboard',
    icon: 'dashboard',
    component: DashboardScreen,
  },
  {
    id: 'audio',
    label: 'Audio',
    icon: 'mic',
    component: AudioRecordingScreen,
  },
  {
    id: 'health',
    label: 'Health',
    icon: 'favorite',
    component: HealthTrackingScreen,
  },
  {
    id: 'alerts',
    label: 'Alerts',
    icon: 'notifications',
    component: AlertsScreen,
  },
];

export default function App() {
  const [activeTab, setActiveTab] = useState<TabType>('dashboard');

  const renderTabBar = () => (
    <View style={styles.tabBar}>
      {tabs.map((tab) => (
        <TouchableOpacity
          key={tab.id}
          style={[
            styles.tabItem,
            activeTab === tab.id && styles.activeTabItem,
          ]}
          onPress={() => setActiveTab(tab.id)}
        >
          <MaterialIcons
            name={tab.icon as any}
            size={24}
            color={activeTab === tab.id ? '#007BFF' : '#6C757D'}
          />
          <Text
            style={[
              styles.tabLabel,
              activeTab === tab.id && styles.activeTabLabel,
            ]}
          >
            {tab.label}
          </Text>
        </TouchableOpacity>
      ))}
    </View>
  );

  const renderScreen = () => {
    const ActiveComponent = tabs.find(tab => tab.id === activeTab)?.component;
    return ActiveComponent ? <ActiveComponent /> : null;
  };

  return (
    <SafeAreaProvider>
      <SafeAreaView style={styles.container}>
        <StatusBar style="auto" />
        
        {/* Header */}
        <View style={styles.header}>
          <View style={styles.headerContent}>
            <MaterialIcons name="shield" size={28} color="#007BFF" />
            <Text style={styles.headerTitle}>Guardian Angel</Text>
          </View>
          <TouchableOpacity style={styles.profileButton}>
            <MaterialIcons name="account-circle" size={28} color="#6C757D" />
          </TouchableOpacity>
        </View>

        {/* Screen Content */}
        <View style={styles.content}>
          {renderScreen()}
        </View>

        {/* Tab Bar */}
        {renderTabBar()}
      </SafeAreaView>
    </SafeAreaProvider>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#fff',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    paddingTop: 8,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#e9ecef',
  },
  headerContent: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  headerTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#212529',
    marginLeft: 8,
  },
  profileButton: {
    padding: 4,
  },
  content: {
    flex: 1,
  },
  tabBar: {
    flexDirection: 'row',
    backgroundColor: '#fff',
    borderTopWidth: 1,
    borderTopColor: '#e9ecef',
    paddingBottom: 8,
    paddingTop: 8,
  },
  tabItem: {
    flex: 1,
    alignItems: 'center',
    paddingVertical: 8,
  },
  activeTabItem: {
    // Add any active tab styling here
  },
  tabLabel: {
    fontSize: 12,
    color: '#6C757D',
    marginTop: 4,
    fontWeight: '500',
  },
  activeTabLabel: {
    color: '#007BFF',
    fontWeight: 'bold',
  },
});
