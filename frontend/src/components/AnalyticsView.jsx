import React from 'react';
import {
  BarChart3,
  TrendingUp,
  PieChart,
  DollarSign,
  ArrowUpRight,
  ShieldCheck,
  Scale
} from 'lucide-react';

export default function AnalyticsView({ language, crops }) {
  const isTamil = language === 'ta';

  const expenses = [
    { category: isTamil ? 'விதை & நாற்றுகள்' : 'Seeds & Saplings', amount: '₹45,000', percentage: 15, color: '#10b981' },
    { category: isTamil ? 'உரம் & உயிரியல் இடுபொருட்கள்' : 'Bio-Fertilizers & Nutrients', amount: '₹68,000', percentage: 22, color: '#06b6d4' },
    { category: isTamil ? 'பாசனம் & மின்சாரம்' : 'Drip & Solar Energy', amount: '₹22,000', percentage: 7, color: '#f59e0b' },
    { category: isTamil ? 'விவசாய கூலி' : 'Farm Labor & Machinery', amount: '₹1,25,000', percentage: 41, color: '#8b5cf6' },
    { category: isTamil ? 'போக்குவரத்து & பேக்கிங்' : 'Logistics & Packaging', amount: '₹46,000', percentage: 15, color: '#ec4899' },
  ];

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {/* Banner */}
      <div style={{
        background: 'linear-gradient(135deg, #1e293b, #0f172a)',
        borderRadius: 'var(--radius-lg)',
        padding: '1.75rem 2rem',
        color: '#ffffff',
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'space-between',
        alignItems: 'center',
        gap: '1rem',
        boxShadow: '0 8px 25px -5px rgba(15, 23, 42, 0.4)'
      }}>
        <div>
          <div style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.4rem',
            padding: '0.2rem 0.6rem',
            borderRadius: '999px',
            backgroundColor: 'rgba(255, 255, 255, 0.15)',
            fontSize: '0.75rem',
            fontWeight: 700,
            marginBottom: '0.5rem'
          }}>
            <BarChart3 size={14} />
            <span>Farm Enterprise Financial Model</span>
          </div>
          <h2 style={{ fontSize: '1.6rem', fontWeight: 800, margin: '0 0 0.3rem 0', color: '#ffffff' }}>
            {isTamil ? 'மகசூல் & நிதி பகுப்பாய்வு' : 'Yield Benchmarking & Financial Analytics'}
          </h2>
          <p style={{ margin: 0, opacity: 0.9, fontSize: '0.875rem' }}>
            {isTamil
              ? 'பயிர்வாரி நிகர லாபம், உற்பத்தி செலவுகள் மற்றும் முதலீட்டின் மீதான வருவாய் (ROI) ஒப்பீடு.'
              : 'Detailed cost-benefit analysis, input expenditure breakdown, and seasonal yield metrics.'
            }
          </p>
        </div>
      </div>

      {/* 3 Analytics Highlights */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
        gap: '1.25rem'
      }}>
        <div className="card">
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{isTamil ? 'மொத்த உற்பத்தி செலவு' : 'Total Input Costs'}</div>
          <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--text-primary)' }}>₹3,06,000</div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>Across 14.5 Acres</div>
        </div>

        <div className="card">
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{isTamil ? 'நிகர லாபம் (Net Profit)' : 'Realized Net Profit'}</div>
          <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--brand-primary-dark)' }}>₹7,04,600</div>
          <div style={{ fontSize: '0.75rem', color: 'var(--status-success)', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.2rem' }}>
            <ArrowUpRight size={14} /> 69.7% Profit Margin
          </div>
        </div>

        <div className="card">
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{isTamil ? 'முதலீட்டின் மீதான வருவாய்' : 'Return on Investment (ROI)'}</div>
          <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--accent-amber)' }}>2.3x (230%)</div>
          <div style={{ fontSize: '0.75rem', color: 'var(--accent-amber)', fontWeight: 600 }}>Top performer: Erode Turmeric</div>
        </div>
      </div>

      {/* Charts Grid */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(360px, 1fr))',
        gap: '1.5rem'
      }}>
        {/* Yield Performance per Crop */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          <h3 style={{ fontSize: '1.1rem', margin: 0 }}>
            {isTamil ? 'பயிர்வாரி உற்பத்தி மகசூல் ஒப்பீடு' : 'Crop Yield Volume Benchmark'}
          </h3>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {crops.map((crop) => (
              <div key={crop.id}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem', marginBottom: '0.35rem' }}>
                  <span style={{ fontWeight: 700 }}>{isTamil ? crop.nameTa : crop.name}</span>
                  <span style={{ fontWeight: 800, color: 'var(--brand-primary-dark)' }}>{crop.estYield}</span>
                </div>
                <div style={{
                  width: '100%',
                  height: '10px',
                  backgroundColor: 'var(--border-subtle)',
                  borderRadius: '999px',
                  overflow: 'hidden'
                }}>
                  <div style={{
                    width: `${crop.progress}%`,
                    height: '100%',
                    background: 'linear-gradient(90deg, var(--brand-primary), var(--brand-primary-light))',
                    borderRadius: '999px'
                  }} />
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '0.2rem' }}>
                  <span>Area: {crop.area}</span>
                  <span>Health: {crop.healthScore}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Input Expense Breakdown */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          <h3 style={{ fontSize: '1.1rem', margin: 0 }}>
            {isTamil ? 'உற்பத்தி செலவினங்கள் பகிர்வு' : 'Farm Input Expenditure Breakdown'}
          </h3>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
            {expenses.map((exp, idx) => (
              <div key={idx}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.825rem', marginBottom: '0.3rem' }}>
                  <span style={{ fontWeight: 600 }}>{exp.category}</span>
                  <span style={{ fontWeight: 700 }}>{exp.amount} ({exp.percentage}%)</span>
                </div>
                <div style={{
                  width: '100%',
                  height: '8px',
                  backgroundColor: 'var(--border-subtle)',
                  borderRadius: '999px',
                  overflow: 'hidden'
                }}>
                  <div style={{
                    width: `${exp.percentage * 2.2}%`,
                    height: '100%',
                    backgroundColor: exp.color,
                    borderRadius: '999px'
                  }} />
                </div>
              </div>
            ))}
          </div>

          <div style={{
            padding: '0.85rem',
            backgroundColor: 'var(--brand-surface)',
            borderRadius: 'var(--radius-sm)',
            fontSize: '0.78rem',
            color: 'var(--brand-primary-dark)',
            lineHeight: 1.45,
            marginTop: 'auto'
          }}>
            🌾 <strong>Cost Optimization Insight:</strong> Switching to automated drip fertigation reduced fertilizer runoff by 28% and cut water utility power costs by ₹14,000 this cycle.
          </div>
        </div>
      </div>
    </div>
  );
}
