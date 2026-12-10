import React from 'react';
import {
  CloudSun,
  Droplets,
  Wind,
  Sun,
  Compass,
  AlertTriangle,
  CheckCircle2,
  Gauge,
  Thermometer,
  CalendarDays
} from 'lucide-react';

export default function WeatherView({ weather, language }) {
  const isTamil = language === 'ta';

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {/* Current Micro-climate hero banner */}
      <div style={{
        background: 'linear-gradient(135deg, #0369a1, #0284c7)',
        borderRadius: 'var(--radius-lg)',
        padding: '2rem 2.25rem',
        color: '#ffffff',
        position: 'relative',
        overflow: 'hidden',
        boxShadow: '0 10px 25px -5px rgba(2, 132, 199, 0.4)'
      }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '1.5rem', position: 'relative', zIndex: 1 }}>
          <div>
            <div style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.4rem',
              padding: '0.25rem 0.65rem',
              borderRadius: '999px',
              backgroundColor: 'rgba(255, 255, 255, 0.2)',
              fontSize: '0.78rem',
              fontWeight: 700,
              marginBottom: '0.75rem'
            }}>
              <CloudSun size={15} />
              <span>Pollachi Agro-Weather Station #TN-88</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'baseline', gap: '1rem', marginBottom: '0.5rem' }}>
              <h2 style={{ fontSize: '3rem', fontWeight: 800, margin: 0, color: '#ffffff' }}>
                {weather.temperature}°C
              </h2>
              <span style={{ fontSize: '1.1rem', opacity: 0.9 }}>
                {isTamil ? weather.conditionTa : weather.condition} • Feels like {weather.feelsLike}°C
              </span>
            </div>
            <p style={{ margin: 0, opacity: 0.9, fontSize: '0.9rem', maxWidth: '600px', lineHeight: 1.5 }}>
              {isTamil
                ? 'தற்போதைய வானிலை களப்பணிகளுக்கும், பூச்சி மருந்து தெளிப்பிற்கும் மிகவும் ஏதுவாக உள்ளது. காற்றில் ஈரப்பதம் 64% மற்றும் மழை வாய்ப்பு மிக குறைவு.'
                : 'Current micro-climate parameters are optimal for foliage nutrient spray and inter-cultivation weeding. No convective showers predicted for today.'
              }
            </p>
          </div>

          {/* Spray Safety Badge */}
          <div style={{
            backgroundColor: 'rgba(255, 255, 255, 0.15)',
            border: '1px solid rgba(255, 255, 255, 0.3)',
            borderRadius: 'var(--radius-md)',
            padding: '1.25rem',
            backdropFilter: 'blur(8px)',
            maxWidth: '300px'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: '#a7f3d0', fontWeight: 700, fontSize: '0.85rem', marginBottom: '0.4rem' }}>
              <CheckCircle2 size={18} />
              <span>{isTamil ? 'மருந்து தெளிப்பு: சிறந்தது' : 'Foliar Spray: IDEAL'}</span>
            </div>
            <p style={{ fontSize: '0.75rem', margin: 0, opacity: 0.9 }}>
              {isTamil
                ? 'காற்று வேகம் 12 கிமீ/மணிக்குள் உள்ளதால் மருந்து வீணாகாது.'
                : 'Wind drift is within safe limits (<15 km/h). Leaf surface absorption will be maximized.'}
            </p>
          </div>
        </div>
      </div>

      {/* Sensor Tiles Grid */}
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
            <Droplets size={24} />
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{isTamil ? 'மண் ஈரப்பதம்' : 'Soil Moisture'}</div>
            <div style={{ fontSize: '1.3rem', fontWeight: 800 }}>{weather.soilMoisture}</div>
            <div style={{ fontSize: '0.72rem', color: 'var(--brand-primary-dark)' }}>Root zone sensor (20cm)</div>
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
            <Wind size={24} />
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{isTamil ? 'காற்று வேகம் & திசை' : 'Wind Speed & Dir'}</div>
            <div style={{ fontSize: '1.3rem', fontWeight: 800 }}>{weather.windSpeed}</div>
            <div style={{ fontSize: '0.72rem', color: 'var(--text-secondary)' }}>Low drift risk</div>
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
            <Sun size={24} />
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{isTamil ? 'புற ஊதா குறியீடு (UV)' : 'UV Solar Index'}</div>
            <div style={{ fontSize: '1.3rem', fontWeight: 800 }}>{weather.uvIndex}</div>
            <div style={{ fontSize: '0.72rem', color: 'var(--accent-amber)' }}>High photosynthesis</div>
          </div>
        </div>

        <div className="card" style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <div style={{
            width: '48px',
            height: '48px',
            borderRadius: 'var(--radius-sm)',
            backgroundColor: 'rgba(100, 116, 139, 0.12)',
            color: '#475569',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            <Gauge size={24} />
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{isTamil ? 'வளிமண்டல அழுத்தம்' : 'Barometer'}</div>
            <div style={{ fontSize: '1.3rem', fontWeight: 800 }}>{weather.barometer}</div>
            <div style={{ fontSize: '0.72rem', color: 'var(--text-secondary)' }}>Stable high pressure</div>
          </div>
        </div>
      </div>

      {/* 5-Day Agricultural Forecast */}
      <div className="card">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '1.25rem' }}>
          <div style={{
            width: '36px',
            height: '36px',
            borderRadius: '8px',
            backgroundColor: 'var(--accent-blue-surface)',
            color: 'var(--accent-blue)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            <CalendarDays size={20} />
          </div>
          <h3 style={{ fontSize: '1.1rem', margin: 0 }}>
            {isTamil ? '5 நாள் வேளாண் வானிலை முன்னறிவிப்பு' : '5-Day Agro-Meteorological Outlook'}
          </h3>
        </div>

        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
          gap: '1rem'
        }}>
          {weather.forecast.map((item, idx) => (
            <div
              key={idx}
              style={{
                padding: '1.25rem 1rem',
                borderRadius: 'var(--radius-sm)',
                border: '1px solid var(--border-subtle)',
                backgroundColor: 'var(--bg-surface-elevated)',
                textAlign: 'center',
                display: 'flex',
                flexDirection: 'column',
                gap: '0.5rem'
              }}
            >
              <div style={{ fontWeight: 700, fontSize: '0.9rem' }}>{item.day}</div>
              <div style={{ fontSize: '2.2rem', margin: '0.2rem 0' }}>{item.icon}</div>
              <div style={{ fontSize: '1.1rem', fontWeight: 800 }}>{item.temp}</div>
              <div style={{
                display: 'inline-flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '0.3rem',
                fontSize: '0.75rem',
                fontWeight: 600,
                color: 'var(--accent-blue)'
              }}>
                <Droplets size={12} /> Rain: {item.rain}
              </div>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
                {item.status}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
