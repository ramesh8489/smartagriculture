import React from 'react';
import {
  Sprout,
  LandPlot,
  TrendingUp,
  IndianRupee,
  Droplets,
  CloudSun,
  ShieldAlert,
  ArrowUpRight,
  ArrowDownRight,
  CheckCircle2,
  AlertTriangle,
  Play,
  FileSpreadsheet
} from 'lucide-react';

export default function Overview({
  language,
  farmerProfile,
  crops,
  weather,
  irrigationZones,
  mandiRates,
  alerts,
  setActiveTab
}) {
  const isTamil = language === 'ta';

  const totalAcres = crops.reduce((acc, c) => acc + parseFloat(c.area), 0);
  const activeAlerts = alerts.filter(a => !a.read);

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>
      {/* Welcome Hero Banner */}
      <div style={{
        background: 'linear-gradient(135deg, #064e3b, #047857)',
        borderRadius: 'var(--radius-lg)',
        padding: '2rem 2.25rem',
        color: '#ffffff',
        position: 'relative',
        overflow: 'hidden',
        boxShadow: '0 10px 25px -5px rgba(6, 78, 59, 0.4)'
      }}>
        {/* Subtle decorative circles */}
        <div style={{
          position: 'absolute',
          top: '-40px',
          right: '-40px',
          width: '200px',
          height: '200px',
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(52, 211, 153, 0.25) 0%, rgba(0,0,0,0) 70%)',
          pointerEvents: 'none'
        }} />

        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '1.5rem', position: 'relative', zIndex: 1 }}>
          <div style={{ maxWidth: '650px' }}>
            <div style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.4rem',
              padding: '0.2rem 0.65rem',
              borderRadius: '999px',
              backgroundColor: 'rgba(52, 211, 153, 0.2)',
              color: '#a7f3d0',
              fontSize: '0.75rem',
              fontWeight: 700,
              marginBottom: '0.75rem'
            }}>
              <Sprout size={14} />
              <span>{isTamil ? 'இயற்கை வேளாண்மை சான்றிதழ் பெற்றது' : '100% Certified Organic Estate'}</span>
            </div>
            <h2 style={{ fontSize: '1.85rem', fontWeight: 800, margin: '0 0 0.5rem 0', color: '#ffffff' }}>
              {isTamil ? `வணக்கம், ${farmerProfile.nameTa}!` : `Vanakkam, ${farmerProfile.name}!`}
            </h2>
            <p style={{ margin: 0, opacity: 0.9, fontSize: '0.95rem', lineHeight: 1.5, color: '#e6f4ea' }}>
              {isTamil
                ? `${farmerProfile.farmName} (${farmerProfile.location}) - இன்றைய மண் ஈரப்பதம் 62% உகந்த அளவில் உள்ளது. தக்காளி சந்தை விலை 20% உயர்ந்துள்ளது.`
                : `${farmerProfile.farmName} (${farmerProfile.location}) - Microclimate sensors indicate favorable conditions. Tomato rates are surging +20% across local mandis.`
              }
            </p>
          </div>

          {/* Quick Action Buttons */}
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem' }}>
            <button
              className="btn"
              onClick={() => setActiveTab('disease')}
              style={{
                backgroundColor: '#ffffff',
                color: '#064e3b',
                fontWeight: 700,
                boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
              }}
            >
              <ShieldAlert size={17} color="#059669" />
              <span>{isTamil ? 'AI இலை ஸ்கேன்' : 'Scan Leaf Disease'}</span>
            </button>
            <button
              className="btn"
              onClick={() => setActiveTab('irrigation')}
              style={{
                backgroundColor: 'rgba(255, 255, 255, 0.15)',
                color: '#ffffff',
                border: '1px solid rgba(255, 255, 255, 0.3)',
                fontWeight: 600,
                backdropFilter: 'blur(8px)'
              }}
            >
              <Droplets size={17} color="#34d399" />
              <span>{isTamil ? 'பாசன கட்டுப்பாடு' : 'Manage Irrigation'}</span>
            </button>
          </div>
        </div>
      </div>

      {/* 4 Metric Stats Grid */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
        gap: '1.25rem'
      }}>
        {/* Metric 1: Total Land */}
        <div className="card" style={{ display: 'flex', alignItems: 'center', gap: '1.25rem' }}>
          <div style={{
            width: '54px',
            height: '54px',
            borderRadius: 'var(--radius-sm)',
            backgroundColor: 'var(--brand-surface)',
            color: 'var(--brand-primary-dark)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexShrink: 0
          }}>
            <LandPlot size={28} />
          </div>
          <div>
            <div style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
              {isTamil ? 'மொத்த நிலப்பரப்பு' : 'Total Land Holding'}
            </div>
            <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--text-primary)' }}>
              {farmerProfile.totalAcres} <span style={{ fontSize: '0.9rem', fontWeight: 600 }}>Acres</span>
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--brand-primary-dark)', fontWeight: 600 }}>
              {totalAcres.toFixed(1)} Acres in Active Sowing
            </div>
          </div>
        </div>

        {/* Metric 2: Active Crops */}
        <div className="card" style={{ display: 'flex', alignItems: 'center', gap: '1.25rem' }}>
          <div style={{
            width: '54px',
            height: '54px',
            borderRadius: 'var(--radius-sm)',
            backgroundColor: 'rgba(16, 185, 129, 0.12)',
            color: '#10b981',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexShrink: 0
          }}>
            <Sprout size={28} />
          </div>
          <div>
            <div style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
              {isTamil ? 'நடப்பு பயிர்கள்' : 'Cultivated Crops'}
            </div>
            <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--text-primary)' }}>
              {crops.length} <span style={{ fontSize: '0.9rem', fontWeight: 600 }}>Varieties</span>
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--status-success)', fontWeight: 600 }}>
              Average Health Index 92%
            </div>
          </div>
        </div>

        {/* Metric 3: Harvest Yield Projection */}
        <div className="card" style={{ display: 'flex', alignItems: 'center', gap: '1.25rem' }}>
          <div style={{
            width: '54px',
            height: '54px',
            borderRadius: 'var(--radius-sm)',
            backgroundColor: 'var(--accent-gold-surface)',
            color: 'var(--accent-amber)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexShrink: 0
          }}>
            <TrendingUp size={28} />
          </div>
          <div>
            <div style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
              {isTamil ? 'எதிர்பார்க்கப்படும் மகசூல்' : 'Projected Harvest'}
            </div>
            <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--text-primary)' }}>
              80.3 <span style={{ fontSize: '0.9rem', fontWeight: 600 }}>Metric Tons</span>
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--accent-amber)', fontWeight: 600 }}>
              Next harvest in 12 days
            </div>
          </div>
        </div>

        {/* Metric 4: Realized Revenue */}
        <div className="card" style={{ display: 'flex', alignItems: 'center', gap: '1.25rem' }}>
          <div style={{
            width: '54px',
            height: '54px',
            borderRadius: 'var(--radius-sm)',
            backgroundColor: 'var(--accent-blue-surface)',
            color: 'var(--accent-blue)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            flexShrink: 0
          }}>
            <IndianRupee size={28} />
          </div>
          <div>
            <div style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', fontWeight: 600 }}>
              {isTamil ? 'காலாண்டு வருவாய்' : 'Quarterly Revenue'}
            </div>
            <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--text-primary)' }}>
              ₹10.10 <span style={{ fontSize: '0.9rem', fontWeight: 600 }}>Lakhs</span>
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--status-success)', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.2rem' }}>
              <ArrowUpRight size={14} /> +18.4% vs last quarter
            </div>
          </div>
        </div>
      </div>

      {/* Main Grid: Live Telemetry + Active Crops */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(420px, 1fr))',
        gap: '1.5rem'
      }}>
        {/* Micro-climate & Weather Widget */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
              <div style={{
                width: '36px',
                height: '36px',
                borderRadius: '8px',
                backgroundColor: 'var(--brand-surface)',
                color: 'var(--brand-primary)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                <CloudSun size={20} />
              </div>
              <h3 style={{ fontSize: '1.05rem', margin: 0 }}>
                {isTamil ? 'நேரலை தட்பவெப்பநிலை & மண் சென்சார்' : 'Live Micro-Climate & Soil Tensiometer'}
              </h3>
            </div>
            <button
              onClick={() => setActiveTab('weather')}
              style={{
                fontSize: '0.8rem',
                color: 'var(--brand-primary)',
                fontWeight: 600,
                background: 'none',
                border: 'none',
                cursor: 'pointer'
              }}
            >
              {isTamil ? 'முழு விவரம் →' : 'View Forecast →'}
            </button>
          </div>

          {/* Current weather metrics row */}
          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(4, 1fr)',
            gap: '0.75rem',
            padding: '1rem',
            backgroundColor: 'var(--bg-surface-elevated)',
            borderRadius: 'var(--radius-sm)',
            border: '1px solid var(--border-subtle)'
          }}>
            <div>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>{isTamil ? 'வெப்பநிலை' : 'Temperature'}</div>
              <div style={{ fontSize: '1.25rem', fontWeight: 800 }}>{weather.temperature}°C</div>
            </div>
            <div>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>{isTamil ? 'மண் ஈரப்பதம்' : 'Soil Moisture'}</div>
              <div style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--brand-primary-dark)' }}>{weather.soilMoisture}</div>
            </div>
            <div>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>{isTamil ? 'ஈரப்பதம்' : 'Humidity'}</div>
              <div style={{ fontSize: '1.25rem', fontWeight: 800 }}>{weather.humidity}%</div>
            </div>
            <div>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>{isTamil ? 'மழை வாய்ப்பு' : 'Rain Prob'}</div>
              <div style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--accent-blue)' }}>{weather.rainfallProb}%</div>
            </div>
          </div>

          <div style={{
            padding: '0.85rem 1rem',
            backgroundColor: 'var(--brand-surface)',
            borderLeft: '4px solid var(--brand-primary)',
            borderRadius: '0 8px 8px 0',
            fontSize: '0.825rem',
            color: 'var(--brand-primary-dark)',
            lineHeight: 1.45
          }}>
            <strong>{isTamil ? 'வேளாண் ஆலோசனை:' : 'Agronomy Alert:'}</strong> {weather.advisory}
          </div>

          {/* Irrigation quick status */}
          <div style={{
            padding: '1rem',
            border: '1px solid var(--border-subtle)',
            borderRadius: 'var(--radius-sm)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <div style={{
                width: '12px',
                height: '12px',
                borderRadius: '50%',
                backgroundColor: '#10b981',
                boxShadow: '0 0 10px #10b981'
              }} />
              <div>
                <div style={{ fontSize: '0.85rem', fontWeight: 700 }}>
                  {isTamil ? 'வாழை சொட்டுநீர் வால்வு இயங்குகிறது' : 'Banana Drip Zone 2 - Running'}
                </div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                  Flow: 85 L/min • Auto-off at 01:00 PM
                </div>
              </div>
            </div>
            <button
              className="btn btn-secondary"
              style={{ fontSize: '0.75rem', padding: '0.4rem 0.8rem' }}
              onClick={() => setActiveTab('irrigation')}
            >
              {isTamil ? 'வால்வு அமைப்புகள்' : 'Control Valves'}
            </button>
          </div>
        </div>

        {/* Crops in Progress Cards */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
              <div style={{
                width: '36px',
                height: '36px',
                borderRadius: '8px',
                backgroundColor: 'var(--brand-surface)',
                color: 'var(--brand-primary)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center'
              }}>
                <Sprout size={20} />
              </div>
              <h3 style={{ fontSize: '1.05rem', margin: 0 }}>
                {isTamil ? 'நடப்பு பயிர் நிலவரம்' : 'Active Cultivation Tracker'}
              </h3>
            </div>
            <button
              onClick={() => setActiveTab('crops')}
              style={{
                fontSize: '0.8rem',
                color: 'var(--brand-primary)',
                fontWeight: 600,
                background: 'none',
                border: 'none',
                cursor: 'pointer'
              }}
            >
              {isTamil ? 'அனைத்து பயிர்கள் →' : 'View All Crops →'}
            </button>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
            {crops.slice(0, 3).map((crop) => (
              <div
                key={crop.id}
                style={{
                  padding: '1rem',
                  border: '1px solid var(--border-subtle)',
                  borderRadius: 'var(--radius-sm)',
                  backgroundColor: 'var(--bg-surface-elevated)',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '0.5rem'
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <div>
                    <h4 style={{ margin: 0, fontSize: '0.95rem', fontWeight: 700 }}>
                      {isTamil ? crop.nameTa : crop.name}
                    </h4>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                      {crop.field} • {crop.area}
                    </div>
                  </div>
                  <span className={`badge ${
                    crop.status === 'Healthy' ? 'badge-success' :
                    crop.status === 'Attention Needed' ? 'badge-warning' : 'badge-info'
                  }`}>
                    {crop.status}
                  </span>
                </div>

                {/* Progress bar */}
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', marginBottom: '0.3rem' }}>
                    <span style={{ color: 'var(--text-muted)' }}>{crop.stage}</span>
                    <span style={{ fontWeight: 700 }}>{crop.progress}%</span>
                  </div>
                  <div style={{
                    width: '100%',
                    height: '6px',
                    backgroundColor: 'var(--border-subtle)',
                    borderRadius: '999px',
                    overflow: 'hidden'
                  }}>
                    <div style={{
                      width: `${crop.progress}%`,
                      height: '100%',
                      backgroundColor: crop.progress > 85 ? 'var(--accent-gold)' : 'var(--brand-primary)',
                      borderRadius: '999px'
                    }} />
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Live Mandi Rates Ticker Section */}
      <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
            <div style={{
              width: '36px',
              height: '36px',
              borderRadius: '8px',
              backgroundColor: 'var(--accent-gold-surface)',
              color: 'var(--accent-amber)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              <TrendingUp size={20} />
            </div>
            <h3 style={{ fontSize: '1.05rem', margin: 0 }}>
              {isTamil ? 'தமிழ்நாடு முக்கிய சந்தை விலை நிலவரம் (நேரலை)' : 'Live Tamil Nadu APMC Mandi Rates'}
            </h3>
          </div>
          <button
            onClick={() => setActiveTab('market')}
            className="btn btn-secondary"
            style={{ fontSize: '0.78rem', padding: '0.4rem 0.85rem' }}
          >
            {isTamil ? 'முழு சந்தை பலகை' : 'Full Market Board'}
          </button>
        </div>

        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
          gap: '1rem'
        }}>
          {mandiRates.slice(0, 4).map((rate, idx) => (
            <div
              key={idx}
              style={{
                padding: '1rem',
                borderRadius: 'var(--radius-sm)',
                border: '1px solid var(--border-subtle)',
                backgroundColor: 'var(--bg-surface-elevated)'
              }}
            >
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{rate.mandi}</div>
              <div style={{ fontSize: '0.9rem', fontWeight: 700, margin: '0.2rem 0' }}>
                {isTamil ? rate.tamilName : rate.commodity}
              </div>
              <div style={{ display: 'flex', alignItems: 'baseline', gap: '0.4rem' }}>
                <span style={{ fontSize: '1.3rem', fontWeight: 800 }}>₹{rate.price}</span>
                <span style={{ fontSize: '0.72rem', color: 'var(--text-secondary)' }}>{rate.unit}</span>
              </div>
              <div style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '0.2rem',
                fontSize: '0.75rem',
                fontWeight: 700,
                marginTop: '0.35rem',
                color: rate.direction === 'up' ? 'var(--status-success)' : 'var(--status-danger)'
              }}>
                {rate.direction === 'up' ? <ArrowUpRight size={14} /> : <ArrowDownRight size={14} />}
                <span>{rate.trend}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
