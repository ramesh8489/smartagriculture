import React from 'react';
import {
  Bell,
  AlertTriangle,
  Info,
  CheckCircle2,
  TrendingUp,
  Clock,
  Trash2
} from 'lucide-react';

export default function AlertsView({ alerts, setAlerts, language, setActiveTab }) {
  const isTamil = language === 'ta';

  const markAllRead = () => {
    setAlerts(prev => prev.map(a => ({ ...a, read: true })));
  };

  const toggleRead = (id) => {
    setAlerts(prev => prev.map(a => a.id === id ? { ...a, read: !a.read } : a));
  };

  const removeAlert = (id) => {
    setAlerts(prev => prev.filter(a => a.id !== id));
  };

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {/* Top Banner */}
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        flexWrap: 'wrap',
        gap: '1rem'
      }}>
        <div>
          <h2 style={{ fontSize: '1.4rem', fontWeight: 800, margin: '0 0 0.25rem 0' }}>
            {isTamil ? 'பண்ணை எச்சரிக்கை & தகவல்கள் மையம்' : 'Farm Incident & Advisory Center'}
          </h2>
          <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>
            Real-time critical events across micro-climate, mandi prices, and sensor telemetry.
          </div>
        </div>

        <button className="btn btn-secondary" onClick={markAllRead}>
          <CheckCircle2 size={16} color="var(--brand-primary)" />
          <span>{isTamil ? 'அனைத்தையும் படித்ததாக குறிக்க' : 'Mark All as Read'}</span>
        </button>
      </div>

      {/* Alert Cards */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        {alerts.map((alert) => {
          const isUrgent = alert.type === 'urgent';
          const isWarning = alert.type === 'warning';

          return (
            <div
              key={alert.id}
              className="card"
              style={{
                borderLeft: `5px solid ${isUrgent ? 'var(--status-danger)' : isWarning ? 'var(--accent-gold)' : 'var(--accent-blue)'}`,
                opacity: alert.read ? 0.75 : 1,
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'flex-start',
                gap: '1.25rem'
              }}
            >
              <div style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
                <div style={{
                  width: '42px',
                  height: '42px',
                  borderRadius: '10px',
                  backgroundColor: isUrgent ? 'rgba(239, 68, 68, 0.12)' : isWarning ? 'var(--accent-gold-surface)' : 'var(--accent-blue-surface)',
                  color: isUrgent ? 'var(--status-danger)' : isWarning ? 'var(--accent-amber)' : 'var(--accent-blue)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0
                }}>
                  {isUrgent ? <AlertTriangle size={22} /> : isWarning ? <AlertTriangle size={22} /> : <Info size={22} />}
                </div>

                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '0.25rem' }}>
                    <h3 style={{ fontSize: '1rem', fontWeight: 700, margin: 0 }}>
                      {isTamil ? alert.titleTa : alert.title}
                    </h3>
                    <span className={`badge ${isUrgent ? 'badge-danger' : isWarning ? 'badge-warning' : 'badge-info'}`}>
                      {alert.type}
                    </span>
                    {!alert.read && (
                      <span style={{
                        width: '8px',
                        height: '8px',
                        borderRadius: '50%',
                        backgroundColor: '#ef4444'
                      }} />
                    )}
                  </div>
                  <p style={{ margin: '0 0 0.5rem 0', fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.45 }}>
                    {alert.description}
                  </p>
                  <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                    <Clock size={12} /> {alert.time}
                  </div>
                </div>
              </div>

              {/* Action buttons */}
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <button
                  className="btn-icon"
                  onClick={() => toggleRead(alert.id)}
                  title={alert.read ? 'Mark as unread' : 'Mark as read'}
                >
                  <CheckCircle2 size={16} color={alert.read ? 'var(--text-muted)' : 'var(--brand-primary)'} />
                </button>
                <button
                  className="btn-icon"
                  onClick={() => removeAlert(alert.id)}
                  title="Dismiss alert"
                >
                  <Trash2 size={16} color="#ef4444" />
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
