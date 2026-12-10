import React, { useState } from 'react';
import {
  TrendingUp,
  ArrowUpRight,
  ArrowDownRight,
  Calculator,
  Building2,
  Sparkles,
  Search,
  BadgeAlert
} from 'lucide-react';

export default function MarketView({ mandiRates, language }) {
  const isTamil = language === 'ta';
  const [searchTerm, setSearchTerm] = useState('');
  const [calcCommodity, setCalcCommodity] = useState(mandiRates[0]);
  const [calcQty, setCalcQty] = useState(25);

  const filteredRates = mandiRates.filter(r =>
    r.commodity.toLowerCase().includes(searchTerm.toLowerCase()) ||
    r.mandi.toLowerCase().includes(searchTerm.toLowerCase()) ||
    r.tamilName.includes(searchTerm)
  );

  const estimatedTotal = (calcQty * calcCommodity.price).toLocaleString('en-IN');

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {/* Banner */}
      <div style={{
        background: 'linear-gradient(135deg, #78350f, #b45309)',
        borderRadius: 'var(--radius-lg)',
        padding: '1.75rem 2rem',
        color: '#ffffff',
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'space-between',
        alignItems: 'center',
        gap: '1rem',
        boxShadow: '0 8px 25px -5px rgba(180, 83, 9, 0.35)'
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
            <TrendingUp size={14} />
            <span>Tamil Nadu Agri Marketing Board (e-NAM Integration)</span>
          </div>
          <h2 style={{ fontSize: '1.6rem', fontWeight: 800, margin: '0 0 0.3rem 0', color: '#ffffff' }}>
            {isTamil ? 'நேரலை மண்டி விலை நிலவரம் & வருவாய் கணக்கீடு' : 'Live Mandi Intelligence & Revenue Estimator'}
          </h2>
          <p style={{ margin: 0, opacity: 0.9, fontSize: '0.875rem' }}>
            {isTamil
              ? 'பொள்ளாச்சி, கோயம்பேடு, ஒட்டன்சத்திரம், ஈரோடு ஆகிய ஒழுங்குமுறை விற்பனைக்கூடங்களின் நேரலை விலைப்பட்டியல்.'
              : 'Real-time prices from Pollachi, Koyambedu, Erode, and Oddanchatram regulated wholesale markets.'
            }
          </p>
        </div>
      </div>

      {/* Main Grid: Price Table + Revenue Estimator */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(360px, 1fr))',
        gap: '1.5rem'
      }}>
        {/* Mandi Price Board */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
            <h3 style={{ fontSize: '1.1rem', margin: 0 }}>
              {isTamil ? 'சந்தை விலை பட்டியல்' : 'Regulated Wholesale Rates'}
            </h3>
            <div style={{ position: 'relative', width: '220px' }}>
              <Search size={16} style={{ position: 'absolute', left: '10px', top: '10px', color: 'var(--text-muted)' }} />
              <input
                type="text"
                className="input"
                placeholder={isTamil ? "பயிர் தேடுக..." : "Search crop or mandi..."}
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                style={{ paddingLeft: '2.1rem', fontSize: '0.8rem' }}
              />
            </div>
          </div>

          <div className="data-table-container">
            <table className="data-table">
              <thead>
                <tr>
                  <th>{isTamil ? 'விளைபொருள்' : 'Commodity'}</th>
                  <th>{isTamil ? 'மண்டி' : 'Mandi'}</th>
                  <th>{isTamil ? 'இன்றைய விலை' : 'Modal Price'}</th>
                  <th>{isTamil ? 'மாற்றம்' : 'Trend'}</th>
                  <th>{isTamil ? 'தேவை' : 'Demand'}</th>
                </tr>
              </thead>
              <tbody>
                {filteredRates.map((rate, idx) => (
                  <tr
                    key={idx}
                    onClick={() => setCalcCommodity(rate)}
                    style={{ cursor: 'pointer' }}
                    title="Click to calculate revenue"
                  >
                    <td>
                      <div style={{ fontWeight: 700 }}>{isTamil ? rate.tamilName : rate.commodity}</div>
                      <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Avg: ₹{rate.stateAverage}</div>
                    </td>
                    <td>
                      <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>{rate.mandi}</div>
                    </td>
                    <td>
                      <div style={{ fontWeight: 800, fontSize: '0.95rem' }}>₹{rate.price}</div>
                      <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>{rate.unit}</div>
                    </td>
                    <td>
                      <span style={{
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '0.2rem',
                        fontSize: '0.75rem',
                        fontWeight: 700,
                        color: rate.direction === 'up' ? 'var(--status-success)' : 'var(--status-danger)'
                      }}>
                        {rate.direction === 'up' ? <ArrowUpRight size={14} /> : <ArrowDownRight size={14} />}
                        {rate.trend}
                      </span>
                    </td>
                    <td>
                      <span className={`badge ${
                        rate.demand === 'Very High' || rate.demand === 'Bullish' ? 'badge-success' :
                        rate.demand === 'High' ? 'badge-info' : 'badge-warning'
                      }`}>
                        {rate.demand}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontStyle: 'italic' }}>
            💡 Tip: Click on any row to automatically load its price into the Harvest Revenue Estimator.
          </div>
        </div>

        {/* Harvest Revenue Estimator Calculator */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
            <div style={{
              width: '38px',
              height: '38px',
              borderRadius: '8px',
              backgroundColor: 'var(--accent-gold-surface)',
              color: 'var(--accent-amber)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              <Calculator size={22} />
            </div>
            <div>
              <h3 style={{ fontSize: '1.1rem', margin: 0 }}>
                {isTamil ? 'அறுவடை வருவாய் கணக்கீடு' : 'Harvest Revenue Calculator'}
              </h3>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                Calculate income based on current mandi spot rates
              </div>
            </div>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div>
              <label style={{ fontSize: '0.8rem', fontWeight: 600, display: 'block', marginBottom: '0.35rem' }}>
                {isTamil ? 'தேர்ந்தெடுக்கப்பட்ட விளைபொருள்:' : 'Selected Crop Commodity:'}
              </label>
              <select
                className="select"
                value={calcCommodity.commodity}
                onChange={(e) => {
                  const match = mandiRates.find(r => r.commodity === e.target.value);
                  if (match) setCalcCommodity(match);
                }}
              >
                {mandiRates.map((r, i) => (
                  <option key={i} value={r.commodity}>
                    {isTamil ? r.tamilName : r.commodity} (₹{r.price} {r.unit})
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label style={{ fontSize: '0.8rem', fontWeight: 600, display: 'block', marginBottom: '0.35rem' }}>
                {isTamil ? `அறுவடை அளவு (${calcCommodity.unit}):` : `Harvest Volume (${calcCommodity.unit}):`}
              </label>
              <input
                type="number"
                min="1"
                className="input"
                value={calcQty}
                onChange={(e) => setCalcQty(Math.max(1, parseInt(e.target.value) || 0))}
              />
            </div>

            {/* Projected Payout Highlight Box */}
            <div style={{
              background: 'linear-gradient(135deg, var(--brand-surface), rgba(16, 185, 129, 0.25))',
              border: '1px solid var(--brand-primary)',
              borderRadius: 'var(--radius-md)',
              padding: '1.5rem',
              textAlign: 'center',
              display: 'flex',
              flexDirection: 'column',
              gap: '0.4rem'
            }}>
              <div style={{ fontSize: '0.8rem', color: 'var(--brand-primary-dark)', fontWeight: 600 }}>
                {isTamil ? 'மதிப்பிடப்பட்ட மொத்த வருவாய்' : 'Estimated Gross Realization'}
              </div>
              <div style={{ fontSize: '2.4rem', fontWeight: 800, color: 'var(--brand-primary-dark)' }}>
                ₹{estimatedTotal}
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                Based on modal rate of ₹{calcCommodity.price} at {calcCommodity.mandi}
              </div>
            </div>

            {/* Market Advisory */}
            <div style={{
              padding: '0.85rem',
              borderRadius: 'var(--radius-sm)',
              backgroundColor: 'var(--bg-surface-elevated)',
              border: '1px solid var(--border-subtle)',
              fontSize: '0.78rem',
              color: 'var(--text-secondary)',
              lineHeight: 1.45
            }}>
              📈 <strong>Market Timing:</strong> Demand for {calcCommodity.commodity} is currently {calcCommodity.demand}. Prices have trended {calcCommodity.trend} over the last 48 hours.
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
