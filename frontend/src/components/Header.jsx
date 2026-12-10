import React from 'react';
import {
  Search,
  Languages,
  Sun,
  Moon,
  Bell,
  MapPin,
  Calendar,
  CloudSun
} from 'lucide-react';

export default function Header({
  activeTab,
  language,
  setLanguage,
  theme,
  setTheme,
  farmerProfile,
  unreadAlertCount,
  setActiveTab
}) {
  const getTabTitles = () => {
    switch (activeTab) {
      case 'overview':
        return {
          title: language === 'ta' ? 'பண்ணை மேலோட்டம்' : 'Farm Command Center',
          subtitle: language === 'ta' ? 'அனைத்து பண்ணை அளவீடுகள் மற்றும் இன்றைய நிகழ்வுகள்' : 'Live sensor metrics, crop status & daily agronomy schedule'
        };
      case 'crops':
        return {
          title: language === 'ta' ? 'பயிர் மேலாண்மை & அறுவடை' : 'Crop Cultivation & Harvest',
          subtitle: language === 'ta' ? 'நடப்பு பயிர்கள், வளர்ச்சி நிலைகள் & மகசூல் கணிப்பு' : 'Field tracking, phenological growth stages & harvest forecasts'
        };
      case 'weather':
        return {
          title: language === 'ta' ? 'வானிலை & வேளாண் ஆலோசனை' : 'Agro-Meteorology & Advisory',
          subtitle: language === 'ta' ? 'பண்ணை மைக்ரோ-கிளைமேட் சென்சார்கள் மற்றும் 5 நாள் முன்னறிவிப்பு' : 'Microclimate sensors, precipitation forecasts & spray safety indices'
        };
      case 'disease':
        return {
          title: language === 'ta' ? 'AI பயிர் நோய் மருத்துவர்' : 'AI Plant Pathology Doctor',
          subtitle: language === 'ta' ? 'இலை புகைப்படத்தை பதிவேற்றி உடனடியாக நோய் மற்றும் சிகிச்சை அறிக' : 'Instant leaf lesion diagnosis with organic & chemical treatment remedies'
        };
      case 'irrigation':
        return {
          title: language === 'ta' ? 'நுண்ணீர் பாசன கட்டுப்பாடு' : 'Precision Irrigation Automation',
          subtitle: language === 'ta' ? 'மண் ஈரப்பதம், வால்வு கட்டுப்பாடு மற்றும் நீர் உபயோகம்' : 'Real-time soil tensiometers, smart solenoid valves & pump logs'
        };
      case 'market':
        return {
          title: language === 'ta' ? 'மண்டி சந்தை நேரலை நிலவரம்' : 'Mandi Market Intelligence',
          subtitle: language === 'ta' ? 'தமிழ்நாடு முக்கிய சந்தை விலைகள் மற்றும் விலை மாற்றங்கள்' : 'Live APMC mandi commodity rates, price spread & revenue estimator'
        };
      case 'sales':
        return {
          title: language === 'ta' ? 'விற்பனை & பில்கள் பதிவேடு' : 'Crop Sales & Invoices',
          subtitle: language === 'ta' ? 'கொள்முதல் விவரங்கள், நிலுவைகள் மற்றும் ரசீதுகள்' : 'B2B buyer contracts, invoice ledger, GST and payment clearance'
        };
      case 'analytics':
        return {
          title: language === 'ta' ? 'வருவாய் & நிதி பகுப்பாய்வு' : 'Yield & Financial Analytics',
          subtitle: language === 'ta' ? 'பயிர்வாரி மகசூல், செலவு மற்றும் லாப ஒப்பீடு' : 'P&L statements, input cost breakdown, and seasonal yield benchmarks'
        };
      case 'assistant':
        return {
          title: language === 'ta' ? 'AI வேளாண் விஞ்ஞானி' : 'AI Agronomist Chatbot',
          subtitle: language === 'ta' ? 'பயிர் சாகுபடி, பூச்சி மேலாண்மை, மானியங்கள் குறித்து கேட்கவும்' : '24/7 intelligent farming guidance powered by agricultural knowledge base'
        };
      case 'alerts':
        return {
          title: language === 'ta' ? 'எச்சரிக்கைகள் & தகவல்கள்' : 'Farm Alerts & Advisories',
          subtitle: language === 'ta' ? 'வானிலை, பூச்சி மற்றும் சந்தை எச்சரிக்கைகள்' : 'High priority agro-climatic alerts and actionable notifications'
        };
      default:
        return { title: 'Uzhavan Agri', subtitle: 'Smart Farming Platform' };
    }
  };

  const { title, subtitle } = getTabTitles();

  return (
    <header style={{
      height: '76px',
      backgroundColor: 'var(--bg-surface)',
      borderBottom: '1px solid var(--border-subtle)',
      padding: '0 2rem',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      gap: '1.5rem',
      position: 'sticky',
      top: 0,
      zIndex: 10,
      boxShadow: '0 1px 3px rgba(0,0,0,0.02)'
    }}>
      {/* Title area */}
      <div style={{ minWidth: 0 }}>
        <h1 style={{
          fontSize: '1.25rem',
          margin: 0,
          fontWeight: 700,
          color: 'var(--text-primary)',
          whiteSpace: 'nowrap',
          overflow: 'hidden',
          textOverflow: 'ellipsis'
        }}>
          {title}
        </h1>
        <p style={{
          fontSize: '0.78rem',
          color: 'var(--text-secondary)',
          margin: 0,
          whiteSpace: 'nowrap',
          overflow: 'hidden',
          textOverflow: 'ellipsis'
        }}>
          {subtitle}
        </p>
      </div>

      {/* Right controls */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
        {/* Location pill */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.4rem',
          padding: '0.35rem 0.75rem',
          borderRadius: 'var(--radius-full)',
          backgroundColor: 'var(--brand-surface)',
          color: 'var(--brand-primary-dark)',
          fontSize: '0.78rem',
          fontWeight: 600
        }}>
          <MapPin size={14} />
          <span>Pollachi, TN (31°C)</span>
        </div>

        {/* Language switch */}
        <button
          className="btn-icon"
          onClick={() => setLanguage(language === 'en' ? 'ta' : 'en')}
          title="Switch Language (English / தமிழ்)"
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.4rem',
            padding: '0.45rem 0.75rem',
            fontWeight: 700,
            fontSize: '0.8rem',
            borderRadius: 'var(--radius-full)'
          }}
        >
          <Languages size={16} />
          <span>{language === 'en' ? 'தமிழ்' : 'English'}</span>
        </button>

        {/* Theme switch */}
        <button
          className="btn-icon"
          onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
          title="Toggle Light/Dark Theme"
          style={{ borderRadius: 'var(--radius-full)' }}
        >
          {theme === 'dark' ? <Sun size={17} color="#fbbf24" /> : <Moon size={17} />}
        </button>

        {/* Notification Bell */}
        <button
          className="btn-icon"
          onClick={() => setActiveTab('alerts')}
          title="View Alerts"
          style={{ position: 'relative', borderRadius: 'var(--radius-full)' }}
        >
          <Bell size={17} />
          {unreadAlertCount > 0 && (
            <span style={{
              position: 'absolute',
              top: '-3px',
              right: '-3px',
              backgroundColor: '#ef4444',
              color: '#ffffff',
              fontSize: '0.65rem',
              fontWeight: 800,
              width: '18px',
              height: '18px',
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              border: '2px solid var(--bg-surface)'
            }}>
              {unreadAlertCount}
            </span>
          )}
        </button>
      </div>
    </header>
  );
}
