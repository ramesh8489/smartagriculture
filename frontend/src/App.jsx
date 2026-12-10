import React, { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import Overview from './components/Overview';
import CropsView from './components/CropsView';
import WeatherView from './components/WeatherView';
import DiseaseDetectionView from './components/DiseaseDetectionView';
import IrrigationView from './components/IrrigationView';
import MarketView from './components/MarketView';
import SalesView from './components/SalesView';
import AnalyticsView from './components/AnalyticsView';
import AssistantView from './components/AssistantView';
import AlertsView from './components/AlertsView';

import {
  initialFarmerProfile,
  initialCrops,
  weatherTelemetry,
  irrigationZones as initialIrrigation,
  mandiRates,
  farmAlerts
} from './data/mockData';

export default function App() {
  const [activeTab, setActiveTab] = useState('overview');
  const [language, setLanguage] = useState('en');
  const [theme, setTheme] = useState('light');

  const [farmerProfile] = useState(initialFarmerProfile);
  const [crops, setCrops] = useState(initialCrops);
  const [irrigationZones, setIrrigationZones] = useState(initialIrrigation);
  const [alerts, setAlerts] = useState(farmAlerts);

  // Sync theme attribute with DOM
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  const unreadAlertCount = alerts.filter(a => !a.read).length;

  const renderActiveTab = () => {
    switch (activeTab) {
      case 'overview':
        return (
          <Overview
            language={language}
            farmerProfile={farmerProfile}
            crops={crops}
            weather={weatherTelemetry}
            irrigationZones={irrigationZones}
            mandiRates={mandiRates}
            alerts={alerts}
            setActiveTab={setActiveTab}
          />
        );
      case 'crops':
        return (
          <CropsView
            crops={crops}
            setCrops={setCrops}
            language={language}
            setActiveTab={setActiveTab}
          />
        );
      case 'weather':
        return (
          <WeatherView
            weather={weatherTelemetry}
            language={language}
          />
        );
      case 'disease':
        return (
          <DiseaseDetectionView
            language={language}
          />
        );
      case 'irrigation':
        return (
          <IrrigationView
            irrigationZones={irrigationZones}
            setIrrigationZones={setIrrigationZones}
            language={language}
          />
        );
      case 'market':
        return (
          <MarketView
            mandiRates={mandiRates}
            language={language}
          />
        );
      case 'sales':
        return (
          <SalesView
            language={language}
            farmerProfile={farmerProfile}
          />
        );
      case 'analytics':
        return (
          <AnalyticsView
            language={language}
            crops={crops}
          />
        );
      case 'assistant':
        return (
          <AssistantView
            language={language}
          />
        );
      case 'alerts':
        return (
          <AlertsView
            alerts={alerts}
            setAlerts={setAlerts}
            language={language}
            setActiveTab={setActiveTab}
          />
        );
      default:
        return (
          <Overview
            language={language}
            farmerProfile={farmerProfile}
            crops={crops}
            weather={weatherTelemetry}
            irrigationZones={irrigationZones}
            mandiRates={mandiRates}
            alerts={alerts}
            setActiveTab={setActiveTab}
          />
        );
    }
  };

  return (
    <div className="app-container">
      {/* Sleek Sidebar */}
      <Sidebar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        language={language}
        farmerProfile={farmerProfile}
        unreadAlertCount={unreadAlertCount}
      />

      {/* Main Content Area */}
      <div className="main-wrapper">
        <Header
          activeTab={activeTab}
          language={language}
          setLanguage={setLanguage}
          theme={theme}
          setTheme={setTheme}
          farmerProfile={farmerProfile}
          unreadAlertCount={unreadAlertCount}
          setActiveTab={setActiveTab}
        />

        <main className="content-area">
          {renderActiveTab()}
        </main>
      </div>
    </div>
  );
}
