import React, { useState } from 'react';
import {
  Sprout,
  Plus,
  Calendar,
  Droplets,
  Layers,
  HeartPulse,
  TrendingUp,
  X,
  CheckCircle2,
  AlertCircle
} from 'lucide-react';

export default function CropsView({
  crops,
  setCrops,
  language,
  setActiveTab
}) {
  const isTamil = language === 'ta';
  const [filter, setFilter] = useState('all');
  const [showAddModal, setShowAddModal] = useState(false);
  const [newCrop, setNewCrop] = useState({
    name: '',
    nameTa: '',
    variety: '',
    field: 'Sector A',
    area: '2.0 Acres',
    sownDate: new Date().toISOString().split('T')[0],
    expectedHarvest: '',
    stage: 'Germination & Vegetative',
    estYield: '5000 kg',
    waterNeeds: 'Medium (Drip)',
    fertilizerStatus: 'Basal manure applied'
  });

  const filteredCrops = crops.filter(c => {
    if (filter === 'healthy') return c.status === 'Healthy';
    if (filter === 'attention') return c.status === 'Attention Needed';
    if (filter === 'harvest') return c.status === 'Ready for Harvest';
    return true;
  });

  const handleAddCropSubmit = (e) => {
    e.preventDefault();
    if (!newCrop.name) return;

    const created = {
      ...newCrop,
      id: `crop-${Date.now()}`,
      progress: 25,
      status: 'Healthy',
      healthScore: 95
    };

    setCrops([created, ...crops]);
    setShowAddModal(false);
    setNewCrop({
      name: '',
      nameTa: '',
      variety: '',
      field: 'Sector A',
      area: '2.0 Acres',
      sownDate: new Date().toISOString().split('T')[0],
      expectedHarvest: '',
      stage: 'Germination & Vegetative',
      estYield: '5000 kg',
      waterNeeds: 'Medium (Drip)',
      fertilizerStatus: 'Basal manure applied'
    });
  };

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {/* Top action bar */}
      <div style={{
        display: 'flex',
        flexWrap: 'wrap',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: '1rem'
      }}>
        {/* Filter Pills */}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
          {[
            { id: 'all', labelEn: 'All Crops', labelTa: 'அனைத்து பயிர்கள்' },
            { id: 'healthy', labelEn: 'Healthy (Optimal)', labelTa: 'ஆரோக்கியமானவை' },
            { id: 'attention', labelEn: 'Needs Attention', labelTa: 'கவனம் தேவை' },
            { id: 'harvest', labelEn: 'Ready for Harvest', labelTa: 'அறுவடைக்கு தயார்' }
          ].map(btn => (
            <button
              key={btn.id}
              onClick={() => setFilter(btn.id)}
              style={{
                padding: '0.45rem 0.9rem',
                borderRadius: 'var(--radius-full)',
                border: '1px solid',
                borderColor: filter === btn.id ? 'var(--brand-primary)' : 'var(--border-subtle)',
                backgroundColor: filter === btn.id ? 'var(--brand-surface)' : 'var(--bg-surface)',
                color: filter === btn.id ? 'var(--brand-primary-dark)' : 'var(--text-secondary)',
                fontWeight: 600,
                fontSize: '0.8rem',
                cursor: 'pointer',
                transition: 'var(--transition-smooth)'
              }}
            >
              {isTamil ? btn.labelTa : btn.labelEn}
            </button>
          ))}
        </div>

        {/* Add Sowing Button */}
        <button
          className="btn btn-primary"
          onClick={() => setShowAddModal(true)}
        >
          <Plus size={18} />
          <span>{isTamil ? 'புதிய பயிர் விதைப்பு பதிவு' : 'Log New Sowing'}</span>
        </button>
      </div>

      {/* Crop Cards Grid */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(350px, 1fr))',
        gap: '1.5rem'
      }}>
        {filteredCrops.map(crop => (
          <div
            key={crop.id}
            className="card"
            style={{
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              gap: '1.25rem'
            }}
          >
            <div>
              {/* Header */}
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.75rem' }}>
                <div>
                  <h3 style={{ fontSize: '1.15rem', margin: 0, fontWeight: 700 }}>
                    {isTamil ? crop.nameTa || crop.name : crop.name}
                  </h3>
                  <div style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>
                    Variety: {crop.variety} • {crop.area}
                  </div>
                </div>
                <span className={`badge ${
                  crop.status === 'Healthy' ? 'badge-success' :
                  crop.status === 'Attention Needed' ? 'badge-warning' : 'badge-info'
                }`}>
                  {crop.status}
                </span>
              </div>

              {/* Field location pill */}
              <div style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '0.4rem',
                fontSize: '0.75rem',
                backgroundColor: 'var(--bg-surface-elevated)',
                padding: '0.25rem 0.6rem',
                borderRadius: '6px',
                color: 'var(--text-secondary)',
                marginBottom: '1rem'
              }}>
                <Layers size={13} />
                <span>{crop.field}</span>
              </div>

              {/* Growth Stage Progress */}
              <div style={{ marginBottom: '1.25rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.78rem', marginBottom: '0.35rem' }}>
                  <span style={{ color: 'var(--text-secondary)', fontWeight: 600 }}>{crop.stage}</span>
                  <span style={{ fontWeight: 800, color: 'var(--brand-primary-dark)' }}>{crop.progress}%</span>
                </div>
                <div style={{
                  width: '100%',
                  height: '8px',
                  backgroundColor: 'var(--border-subtle)',
                  borderRadius: '999px',
                  overflow: 'hidden'
                }}>
                  <div style={{
                    width: `${crop.progress}%`,
                    height: '100%',
                    backgroundColor: crop.progress > 90 ? 'var(--accent-gold)' : 'var(--brand-primary)',
                    borderRadius: '999px',
                    transition: 'width 0.4s ease'
                  }} />
                </div>
              </div>

              {/* Key Attributes Grid */}
              <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(2, 1fr)',
                gap: '0.75rem',
                fontSize: '0.78rem',
                padding: '0.85rem',
                backgroundColor: 'var(--bg-surface-elevated)',
                borderRadius: 'var(--radius-sm)'
              }}>
                <div>
                  <div style={{ color: 'var(--text-muted)' }}>{isTamil ? 'விதைத்த தேதி' : 'Sown Date'}</div>
                  <div style={{ fontWeight: 700 }}>{crop.sownDate}</div>
                </div>
                <div>
                  <div style={{ color: 'var(--text-muted)' }}>{isTamil ? 'எதிர்பார்க்கும் அறுவடை' : 'Harvest Due'}</div>
                  <div style={{ fontWeight: 700 }}>{crop.expectedHarvest}</div>
                </div>
                <div>
                  <div style={{ color: 'var(--text-muted)' }}>{isTamil ? 'எதிர்பார்க்கும் மகசூல்' : 'Projected Yield'}</div>
                  <div style={{ fontWeight: 700, color: 'var(--brand-primary-dark)' }}>{crop.estYield}</div>
                </div>
                <div>
                  <div style={{ color: 'var(--text-muted)' }}>{isTamil ? 'ஆரோக்கிய குறியீடு' : 'Health Score'}</div>
                  <div style={{ fontWeight: 700, color: crop.healthScore >= 90 ? 'var(--status-success)' : 'var(--status-warning)' }}>
                    {crop.healthScore}/100
                  </div>
                </div>
              </div>

              {/* Advisory note */}
              <div style={{ marginTop: '0.85rem', fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                <strong>💧 {isTamil ? 'பாசன தேவை:' : 'Water:'}</strong> {crop.waterNeeds}
              </div>
            </div>

            {/* Action buttons */}
            <div style={{ display: 'flex', gap: '0.5rem', paddingTop: '0.75rem', borderTop: '1px solid var(--border-subtle)' }}>
              <button
                className="btn btn-secondary"
                style={{ flex: 1, fontSize: '0.75rem', padding: '0.45rem' }}
                onClick={() => setActiveTab('irrigation')}
              >
                <Droplets size={14} color="var(--brand-primary)" />
                <span>{isTamil ? 'பாசனம்' : 'Irrigate'}</span>
              </button>
              <button
                className="btn btn-secondary"
                style={{ flex: 1, fontSize: '0.75rem', padding: '0.45rem' }}
                onClick={() => setActiveTab('disease')}
              >
                <HeartPulse size={14} color="#ef4444" />
                <span>{isTamil ? 'நோய் ஸ்கேன்' : 'Diagnosis'}</span>
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Add Sowing Modal */}
      {showAddModal && (
        <div style={{
          position: 'fixed',
          inset: 0,
          backgroundColor: 'rgba(0,0,0,0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 100,
          padding: '1rem',
          backdropFilter: 'blur(4px)'
        }}>
          <div className="card card-elevated" style={{
            width: '100%',
            maxWidth: '520px',
            maxHeight: '90vh',
            overflowY: 'auto'
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
              <h3 style={{ margin: 0, fontSize: '1.2rem' }}>
                {isTamil ? 'புதிய பயிர் விதைப்பு பதிவு' : 'Log New Crop Sowing'}
              </h3>
              <button className="btn-icon" onClick={() => setShowAddModal(false)}>
                <X size={18} />
              </button>
            </div>

            <form onSubmit={handleAddCropSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div>
                <label style={{ fontSize: '0.8rem', fontWeight: 600, display: 'block', marginBottom: '0.3rem' }}>
                  {isTamil ? 'பயிர் பெயர் (Crop Name)' : 'Crop Name'}
                </label>
                <input
                  type="text"
                  className="input"
                  placeholder="e.g. Cotton (காட்டன்), Maize (மக்காச்சோளம்)"
                  value={newCrop.name}
                  onChange={(e) => setNewCrop({ ...newCrop, name: e.target.value })}
                  required
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
                <div>
                  <label style={{ fontSize: '0.8rem', fontWeight: 600, display: 'block', marginBottom: '0.3rem' }}>
                    {isTamil ? 'பயிர் ரகம் (Variety)' : 'Variety'}
                  </label>
                  <input
                    type="text"
                    className="input"
                    placeholder="e.g. RCH 659"
                    value={newCrop.variety}
                    onChange={(e) => setNewCrop({ ...newCrop, variety: e.target.value })}
                  />
                </div>
                <div>
                  <label style={{ fontSize: '0.8rem', fontWeight: 600, display: 'block', marginBottom: '0.3rem' }}>
                    {isTamil ? 'பரப்பளவு (Area)' : 'Area (Acres)'}
                  </label>
                  <input
                    type="text"
                    className="input"
                    value={newCrop.area}
                    onChange={(e) => setNewCrop({ ...newCrop, area: e.target.value })}
                  />
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
                <div>
                  <label style={{ fontSize: '0.8rem', fontWeight: 600, display: 'block', marginBottom: '0.3rem' }}>
                    {isTamil ? 'விதைத்த தேதி' : 'Sowing Date'}
                  </label>
                  <input
                    type="date"
                    className="input"
                    value={newCrop.sownDate}
                    onChange={(e) => setNewCrop({ ...newCrop, sownDate: e.target.value })}
                  />
                </div>
                <div>
                  <label style={{ fontSize: '0.8rem', fontWeight: 600, display: 'block', marginBottom: '0.3rem' }}>
                    {isTamil ? 'எதிர்பார்க்கும் அறுவடை' : 'Target Harvest'}
                  </label>
                  <input
                    type="date"
                    className="input"
                    value={newCrop.expectedHarvest}
                    onChange={(e) => setNewCrop({ ...newCrop, expectedHarvest: e.target.value })}
                  />
                </div>
              </div>

              <div>
                <label style={{ fontSize: '0.8rem', fontWeight: 600, display: 'block', marginBottom: '0.3rem' }}>
                  {isTamil ? 'பண்ணை பகுதி (Plot/Sector)' : 'Plot / Sector'}
                </label>
                <select
                  className="select"
                  value={newCrop.field}
                  onChange={(e) => setNewCrop({ ...newCrop, field: e.target.value })}
                >
                  <option value="Sector A - North Valley">Sector A - North Valley</option>
                  <option value="Sector B - Orchard Slope">Sector B - Orchard Slope</option>
                  <option value="Sector C - Polyhouse Zone">Sector C - Polyhouse Zone</option>
                  <option value="Sector D - East Terrace">Sector D - East Terrace</option>
                </select>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '0.75rem' }}>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => setShowAddModal(false)}
                >
                  {isTamil ? 'ரத்து' : 'Cancel'}
                </button>
                <button type="submit" className="btn btn-primary">
                  {isTamil ? 'சேமிக்குக' : 'Save Sowing'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
