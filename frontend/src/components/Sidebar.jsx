import React from 'react';
import {
  LayoutDashboard,
  Sprout,
  CloudSun,
  ShieldAlert,
  Droplets,
  TrendingUp,
  ReceiptText,
  BarChart3,
  Bot,
  Bell,
  ChevronRight,
  Sparkles
} from 'lucide-react';

export default function Sidebar({
  activeTab,
  setActiveTab,
  language,
  farmerProfile,
  unreadAlertCount
}) {
  const menuItems = [
    { id: 'overview', icon: LayoutDashboard, labelEn: 'Overview', labelTa: 'முகப்பு மேலோட்டம்' },
    { id: 'crops', icon: Sprout, labelEn: 'Crops & Harvest', labelTa: 'பயிர்கள் & அறுவடை' },
    { id: 'weather', icon: CloudSun, labelEn: 'Weather & Agro', labelTa: 'வானிலை & முன்னறிவிப்பு' },
    { id: 'disease', icon: ShieldAlert, labelEn: 'AI Disease Doctor', labelTa: 'AI நோய் கண்டறிதல்' },
    { id: 'irrigation', icon: Droplets, labelEn: 'Smart Irrigation', labelTa: 'நுண்ணீர் பாசனம்' },
    { id: 'market', icon: TrendingUp, labelEn: 'Mandi Prices', labelTa: 'மண்டி சந்தை நிலவரம்' },
    { id: 'sales', icon: ReceiptText, labelEn: 'Sales & Invoices', labelTa: 'விற்பனை & பில்கள்' },
    { id: 'analytics', icon: BarChart3, labelEn: 'Financial Analytics', labelTa: 'வருவாய் பகுப்பாய்வு' },
    { id: 'assistant', icon: Bot, labelEn: 'AI Agri Assistant', labelTa: 'AI வேளாண் ஆலோசகர்' },
    { id: 'alerts', icon: Bell, labelEn: 'Alerts', labelTa: 'எச்சரிக்கைகள்', badge: unreadAlertCount },
  ];

  return (
    <aside style={{
      width: '280px',
      backgroundColor: 'var(--sidebar-bg)',
      color: 'var(--sidebar-text)',
      display: 'flex',
      flexDirection: 'column',
      borderRight: '1px solid var(--border-subtle)',
      flexShrink: 0,
      transition: 'var(--transition-smooth)',
      zIndex: 20
    }}>
      {/* Brand Header */}
      <div style={{
        padding: '1.5rem 1.25rem',
        borderBottom: '1px solid rgba(255, 255, 255, 0.08)',
        display: 'flex',
        alignItems: 'center',
        gap: '0.75rem'
      }}>
        <div style={{
          width: '42px',
          height: '42px',
          borderRadius: '12px',
          background: 'linear-gradient(135deg, #10b981, #059669)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: '#ffffff',
          boxShadow: '0 4px 14px rgba(16, 185, 129, 0.4)'
        }}>
          <Sprout size={24} />
        </div>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <h1 style={{
              fontSize: '1.2rem',
              color: '#ffffff',
              fontWeight: 800,
              letterSpacing: '-0.02em',
              margin: 0
            }}>
              {language === 'ta' ? 'உழவன் அக்ரி' : 'Uzhavan Agri'}
            </h1>
            <span style={{
              fontSize: '0.65rem',
              padding: '0.15rem 0.4rem',
              borderRadius: '999px',
              backgroundColor: 'rgba(16, 185, 129, 0.2)',
              color: '#34d399',
              fontWeight: 700
            }}>PRO</span>
          </div>
          <p style={{
            fontSize: '0.72rem',
            color: 'var(--sidebar-text)',
            opacity: 0.7,
            margin: 0
          }}>
            {language === 'ta' ? 'நவீன விவசாய தளம்' : 'Smart Farm Management'}
          </p>
        </div>
      </div>

      {/* Navigation Items */}
      <nav style={{
        flex: 1,
        padding: '1rem 0.75rem',
        overflowY: 'auto',
        display: 'flex',
        flexDirection: 'column',
        gap: '0.25rem'
      }}>
        {menuItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;

          return (
            <button
              key={item.id}
              onClick={() => setActiveTab(item.id)}
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                padding: '0.75rem 1rem',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: isActive ? 'rgba(16, 185, 129, 0.18)' : 'transparent',
                color: isActive ? '#34d399' : 'var(--sidebar-text)',
                border: 'none',
                cursor: 'pointer',
                transition: 'var(--transition-smooth)',
                fontWeight: isActive ? 600 : 500,
                fontSize: '0.875rem',
                textAlign: 'left',
                width: '100%',
                outline: 'none',
                position: 'relative'
              }}
              onMouseEnter={(e) => {
                if (!isActive) e.currentTarget.style.backgroundColor = 'var(--sidebar-hover)';
              }}
              onMouseLeave={(e) => {
                if (!isActive) e.currentTarget.style.backgroundColor = 'transparent';
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                <Icon size={19} color={isActive ? '#10b981' : 'currentColor'} />
                <span>{language === 'ta' ? item.labelTa : item.labelEn}</span>
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                {item.badge > 0 && (
                  <span style={{
                    backgroundColor: '#ef4444',
                    color: '#ffffff',
                    fontSize: '0.7rem',
                    fontWeight: 700,
                    padding: '0.1rem 0.45rem',
                    borderRadius: '999px',
                    lineHeight: 1.2
                  }}>
                    {item.badge}
                  </span>
                )}
                {isActive && (
                  <div style={{
                    width: '4px',
                    height: '16px',
                    borderRadius: '2px',
                    backgroundColor: '#10b981'
                  }} />
                )}
              </div>
            </button>
          );
        })}
      </nav>

      {/* AI Assistant Banner */}
      <div style={{
        padding: '0.85rem 1rem',
        margin: '0 0.75rem 0.75rem',
        borderRadius: 'var(--radius-sm)',
        background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.15), rgba(6, 182, 212, 0.15))',
        border: '1px solid rgba(16, 185, 129, 0.25)',
        cursor: 'pointer'
      }}
      onClick={() => setActiveTab('assistant')}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.25rem' }}>
          <Sparkles size={16} color="#34d399" />
          <span style={{ fontSize: '0.8rem', fontWeight: 700, color: '#34d399' }}>
            {language === 'ta' ? 'AI உதவிக்குறிப்பு' : 'AI Crop Advisory'}
          </span>
        </div>
        <p style={{ fontSize: '0.72rem', color: 'rgba(255,255,255,0.7)', margin: 0 }}>
          {language === 'ta' ? 'உடனடி பூச்சி மற்றும் உரம் ஆலோசனை கேட்கலாம்' : 'Instant advice on pest control & soil fertility'}
        </p>
      </div>

      {/* Farmer Profile Footer */}
      <div style={{
        padding: '1rem',
        borderTop: '1px solid rgba(255, 255, 255, 0.08)',
        display: 'flex',
        alignItems: 'center',
        gap: '0.75rem',
        backgroundColor: 'rgba(0,0,0,0.2)'
      }}>
        <div style={{
          width: '38px',
          height: '38px',
          borderRadius: '50%',
          backgroundColor: '#059669',
          color: '#ffffff',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontWeight: 700,
          fontSize: '0.9rem',
          flexShrink: 0,
          border: '2px solid rgba(52, 211, 153, 0.4)'
        }}>
          KR
        </div>
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{
            fontSize: '0.85rem',
            fontWeight: 600,
            color: '#ffffff',
            whiteSpace: 'nowrap',
            overflow: 'hidden',
            textOverflow: 'ellipsis'
          }}>
            {language === 'ta' ? farmerProfile.nameTa : farmerProfile.name}
          </div>
          <div style={{
            fontSize: '0.72rem',
            color: '#9cbca1',
            whiteSpace: 'nowrap',
            overflow: 'hidden',
            textOverflow: 'ellipsis'
          }}>
            {farmerProfile.farmName}
          </div>
        </div>
      </div>
    </aside>
  );
}
