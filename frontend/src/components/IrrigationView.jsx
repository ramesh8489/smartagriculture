import React, { useState } from 'react';
import {
  Droplets,
  Power,
  Clock,
  Gauge,
  Activity,
  CheckCircle2,
  AlertCircle,
  PlayCircle,
  PauseCircle
} from 'lucide-react';

export default function IrrigationView({
  irrigationZones,
  setIrrigationZones,
  language
}) {
  const isTamil = language === 'ta';
  const [masterPumpOn, setMasterPumpOn] = useState(true);

  const toggleZoneValve = (id) => {
    setIrrigationZones(zones =>
      zones.map(z => {
        if (z.id === id) {
          const newState = !z.valveOpen;
          return {
            ...z,
            valveOpen: newState,
            status: newState ? 'Active' : 'Idle',
            lastRun: newState ? 'Currently Running' : 'Just Stopped'
          };
        }
        return z;
      })
    );
  };

  const totalFlow = irrigationZones
    .filter(z => z.valveOpen)
    .reduce((acc, z) => acc + parseInt(z.flowRate, 10), 0);

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {/* Telemetry Header */}
      <div style={{
        background: 'linear-gradient(135deg, #047857, #065f46)',
        borderRadius: 'var(--radius-lg)',
        padding: '1.75rem 2rem',
        color: '#ffffff',
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'space-between',
        alignItems: 'center',
        gap: '1rem',
        boxShadow: '0 8px 25px -5px rgba(4, 120, 87, 0.35)'
      }}>
        <div>
          <div style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.4rem',
            padding: '0.2rem 0.6rem',
            borderRadius: '999px',
            backgroundColor: 'rgba(255, 255, 255, 0.2)',
            fontSize: '0.75rem',
            fontWeight: 700,
            marginBottom: '0.5rem'
          }}>
            <Droplets size={14} />
            <span>Smart Hydro-Automation Network (LoRaWAN)</span>
          </div>
          <h2 style={{ fontSize: '1.6rem', fontWeight: 800, margin: '0 0 0.3rem 0', color: '#ffffff' }}>
            {isTamil ? 'நுண்ணீர் பாசன தானியங்கி மையம்' : 'Automated Micro-Irrigation Control'}
          </h2>
          <p style={{ margin: 0, opacity: 0.9, fontSize: '0.875rem' }}>
            {isTamil
              ? 'மண் ஈரப்பதம், சோலனாய்டு வால்வுகள் மற்றும் போர்வெல் மோட்டாரை ஒரே இடத்தில் இருந்து கட்டுப்படுத்தலாம்.'
              : 'Real-time telemetry from capacitive soil moisture sensors with solenoid valve toggles and flow rate.'
            }
          </p>
        </div>

        {/* Master Motor Switch */}
        <div style={{
          backgroundColor: 'rgba(255, 255, 255, 0.15)',
          borderRadius: 'var(--radius-md)',
          padding: '1rem 1.25rem',
          backdropFilter: 'blur(8px)',
          display: 'flex',
          alignItems: 'center',
          gap: '1.25rem',
          border: '1px solid rgba(255, 255, 255, 0.25)'
        }}>
          <div>
            <div style={{ fontSize: '0.75rem', opacity: 0.9 }}>{isTamil ? 'முதன்மை போர்வெல் மோட்டார்' : 'Master 7.5 HP Borewell'}</div>
            <div style={{ fontSize: '1.1rem', fontWeight: 800 }}>
              {masterPumpOn ? (isTamil ? 'இயங்குகிறது (ON)' : 'RUNNING (ON)') : (isTamil ? 'நிறுத்தப்பட்டது (OFF)' : 'OFFLINE')}
            </div>
          </div>
          <button
            onClick={() => setMasterPumpOn(!masterPumpOn)}
            style={{
              width: '46px',
              height: '46px',
              borderRadius: '50%',
              backgroundColor: masterPumpOn ? '#10b981' : '#ef4444',
              color: '#ffffff',
              border: 'none',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              boxShadow: '0 4px 12px rgba(0,0,0,0.2)',
              transition: 'var(--transition-smooth)'
            }}
          >
            <Power size={22} />
          </button>
        </div>
      </div>

      {/* Summary KPI Cards */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
        gap: '1.25rem'
      }}>
        <div className="card" style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <div style={{
            width: '48px',
            height: '48px',
            borderRadius: 'var(--radius-sm)',
            backgroundColor: 'var(--brand-surface)',
            color: 'var(--brand-primary)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            <Activity size={24} />
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{isTamil ? 'செயலில் உள்ள பாசன வால்வுகள்' : 'Active Valves'}</div>
            <div style={{ fontSize: '1.4rem', fontWeight: 800 }}>
              {irrigationZones.filter(z => z.valveOpen).length} / {irrigationZones.length}
            </div>
            <div style={{ fontSize: '0.72rem', color: 'var(--brand-primary-dark)' }}>
              {totalFlow > 0 ? `${totalFlow} L/min combined flow` : 'Zero active flow'}
            </div>
          </div>
        </div>

        <div className="card" style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <div style={{
            width: '48px',
            height: '48px',
            borderRadius: 'var(--radius-sm)',
            backgroundColor: 'var(--accent-blue-surface)',
            color: 'var(--accent-blue)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            <Droplets size={24} />
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{isTamil ? 'இன்றைய நீர் நுகர்வு' : 'Water Delivered Today'}</div>
            <div style={{ fontSize: '1.4rem', fontWeight: 800 }}>14,250 Liters</div>
            <div style={{ fontSize: '0.72rem', color: 'var(--accent-blue)' }}>38% water saved via drip</div>
          </div>
        </div>

        <div className="card" style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <div style={{
            width: '48px',
            height: '48px',
            borderRadius: 'var(--radius-sm)',
            backgroundColor: 'var(--accent-gold-surface)',
            color: 'var(--accent-amber)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            <Clock size={24} />
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{isTamil ? 'அடுத்த தானியங்கி சுழற்சி' : 'Next Auto-Cycle'}</div>
            <div style={{ fontSize: '1.2rem', fontWeight: 800 }}>05:30 PM</div>
            <div style={{ fontSize: '0.72rem', color: 'var(--text-secondary)' }}>Sector A Paddy (2 hrs)</div>
          </div>
        </div>
      </div>

      {/* Sector Valve Cards */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <h3 style={{ fontSize: '1.15rem', margin: 0, fontWeight: 700 }}>
          {isTamil ? 'பாசன பிரிவுகள் & சென்சார்கள்' : 'Irrigation Sectors & Valve Status'}
        </h3>

        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))',
          gap: '1.25rem'
        }}>
          {irrigationZones.map((zone) => (
            <div
              key={zone.id}
              className="card"
              style={{
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                gap: '1.25rem',
                borderLeft: `5px solid ${zone.valveOpen ? 'var(--brand-primary)' : 'var(--border-subtle)'}`
              }}
            >
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.5rem' }}>
                  <div>
                    <h4 style={{ margin: 0, fontSize: '1.05rem', fontWeight: 700 }}>
                      {isTamil ? zone.nameTa : zone.name}
                    </h4>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                      Method: {zone.method}
                    </div>
                  </div>
                  <span className={`badge ${zone.valveOpen ? 'badge-success' : 'badge-info'}`}>
                    {zone.status}
                  </span>
                </div>

                {/* Soil moisture gauge */}
                <div style={{ marginTop: '0.85rem' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.78rem', marginBottom: '0.35rem' }}>
                    <span style={{ color: 'var(--text-secondary)' }}>{isTamil ? 'மண் ஈரப்பதம்' : 'Soil Moisture'}</span>
                    <span style={{ fontWeight: 800, color: 'var(--brand-primary-dark)' }}>{zone.soilMoisture}%</span>
                  </div>
                  <div style={{
                    width: '100%',
                    height: '8px',
                    backgroundColor: 'var(--border-subtle)',
                    borderRadius: '999px',
                    overflow: 'hidden'
                  }}>
                    <div style={{
                      width: `${zone.soilMoisture}%`,
                      height: '100%',
                      backgroundColor: 'var(--brand-primary)',
                      borderRadius: '999px'
                    }} />
                  </div>
                </div>

                <div style={{
                  display: 'grid',
                  gridTemplateColumns: '1fr 1fr',
                  gap: '0.5rem',
                  fontSize: '0.75rem',
                  marginTop: '1rem',
                  padding: '0.75rem',
                  backgroundColor: 'var(--bg-surface-elevated)',
                  borderRadius: 'var(--radius-sm)'
                }}>
                  <div>
                    <div style={{ color: 'var(--text-muted)' }}>Flow Rate</div>
                    <div style={{ fontWeight: 700 }}>{zone.flowRate}</div>
                  </div>
                  <div>
                    <div style={{ color: 'var(--text-muted)' }}>Last Completed</div>
                    <div style={{ fontWeight: 700 }}>{zone.lastRun}</div>
                  </div>
                </div>

                <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '0.75rem' }}>
                  <strong>⏰ {isTamil ? 'அட்டவணை:' : 'Schedule:'}</strong> {zone.nextSchedule}
                </div>
              </div>

              {/* Toggle switch button */}
              <button
                className={`btn ${zone.valveOpen ? 'btn-secondary' : 'btn-primary'}`}
                onClick={() => toggleZoneValve(zone.id)}
                style={{ width: '100%' }}
              >
                {zone.valveOpen ? (
                  <>
                    <PauseCircle size={16} color="#ef4444" />
                    <span>{isTamil ? 'வால்வை மூடு (Stop Water)' : 'Stop Irrigation Valve'}</span>
                  </>
                ) : (
                  <>
                    <PlayCircle size={16} />
                    <span>{isTamil ? 'வால்வை திற (Open Valve)' : 'Start Irrigation Valve'}</span>
                  </>
                )}
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
