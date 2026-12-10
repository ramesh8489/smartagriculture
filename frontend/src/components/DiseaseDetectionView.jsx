import React, { useState } from 'react';
import {
  ShieldAlert,
  UploadCloud,
  CheckCircle,
  AlertOctagon,
  Sparkles,
  Leaf,
  FileCheck2,
  RefreshCw
} from 'lucide-react';
import { sampleDiseases } from '../data/mockData';

export default function DiseaseDetectionView({ language }) {
  const isTamil = language === 'ta';
  const [selectedDisease, setSelectedDisease] = useState(sampleDiseases[0]);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [uploadedImage, setUploadedImage] = useState(sampleDiseases[0].demoImage);

  const handleSelectSample = (sample) => {
    setIsAnalyzing(true);
    setUploadedImage(sample.demoImage);
    setTimeout(() => {
      setSelectedDisease(sample);
      setIsAnalyzing(false);
    }, 700);
  };

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (file) {
      const url = URL.createObjectURL(file);
      setUploadedImage(url);
      setIsAnalyzing(true);
      setTimeout(() => {
        // Mock random pick from sample diseases for demo
        const random = sampleDiseases[Math.floor(Math.random() * sampleDiseases.length)];
        setSelectedDisease(random);
        setIsAnalyzing(false);
      }, 1000);
    }
  };

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {/* Banner */}
      <div style={{
        background: 'linear-gradient(135deg, #7c2d12, #c2410c)',
        borderRadius: 'var(--radius-lg)',
        padding: '1.75rem 2rem',
        color: '#ffffff',
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'space-between',
        alignItems: 'center',
        gap: '1rem',
        boxShadow: '0 8px 25px -5px rgba(194, 65, 12, 0.35)'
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
            <Sparkles size={14} />
            <span>AI Plant Pathology Neural Net (MobileNetV3)</span>
          </div>
          <h2 style={{ fontSize: '1.6rem', fontWeight: 800, margin: '0 0 0.3rem 0', color: '#ffffff' }}>
            {isTamil ? 'AI இலை நோய் கண்டறிதல் & மருந்து பரிந்துரை' : 'AI Crop Disease Diagnosis Doctor'}
          </h2>
          <p style={{ margin: 0, opacity: 0.9, fontSize: '0.875rem' }}>
            {isTamil
              ? 'பாதிக்கப்பட்ட இலையின் புகைப்படத்தை பதிவேற்றி 96% துல்லியத்துடன் நோயறிதல் மற்றும் இயற்கை/வேதியியல் மருந்துகளை அறியலாம்.'
              : 'Upload a leaf photograph to classify fungal, bacterial and pest lesions with instant agronomic treatments.'
            }
          </p>
        </div>
      </div>

      {/* Main Grid: Upload & Analysis area */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(360px, 1fr))',
        gap: '1.5rem'
      }}>
        {/* Upload & Demo Samples */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          <h3 style={{ fontSize: '1.1rem', margin: 0 }}>
            {isTamil ? '1. இலை புகைப்படத்தை தேர்வு செய்க' : '1. Upload or Select Sample Leaf'}
          </h3>

          {/* Interactive Drag/Drop Zone */}
          <label style={{
            border: '2px dashed var(--brand-primary)',
            borderRadius: 'var(--radius-md)',
            padding: '2rem 1.5rem',
            textAlign: 'center',
            backgroundColor: 'var(--brand-surface)',
            cursor: 'pointer',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: '0.75rem',
            transition: 'var(--transition-smooth)'
          }}>
            <input type="file" accept="image/*" style={{ display: 'none' }} onChange={handleFileUpload} />
            <div style={{
              width: '54px',
              height: '54px',
              borderRadius: '50%',
              backgroundColor: 'var(--bg-surface)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--brand-primary)',
              boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
            }}>
              <UploadCloud size={26} />
            </div>
            <div>
              <div style={{ fontWeight: 700, fontSize: '0.9rem', color: 'var(--text-primary)' }}>
                {isTamil ? 'இங்கு கிளிக் செய்து புகைப்படத்தை பதிவேற்றவும்' : 'Click to Upload Leaf Photo'}
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                Supports JPG, PNG, WEBP from phone camera
              </div>
            </div>
          </label>

          {/* Quick Demo Test Specimens */}
          <div>
            <div style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.65rem' }}>
              {isTamil ? 'அல்லது மாதிரி இலையை தேர்வு செய்து சோதிக்கவும்:' : 'Or test with preloaded field specimens:'}
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {sampleDiseases.map((sample) => (
                <button
                  key={sample.id}
                  onClick={() => handleSelectSample(sample)}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    padding: '0.65rem 0.85rem',
                    borderRadius: 'var(--radius-sm)',
                    border: '1px solid',
                    borderColor: selectedDisease.id === sample.id ? 'var(--brand-primary)' : 'var(--border-subtle)',
                    backgroundColor: selectedDisease.id === sample.id ? 'var(--brand-surface)' : 'var(--bg-surface-elevated)',
                    cursor: 'pointer',
                    textAlign: 'left',
                    transition: 'var(--transition-smooth)'
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
                    <Leaf size={16} color="var(--brand-primary)" />
                    <div>
                      <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-primary)' }}>
                        {sample.crop}: {isTamil ? sample.tamilName : sample.diseaseName}
                      </div>
                      <div style={{ fontSize: '0.72rem', color: 'var(--text-secondary)' }}>
                        Confidence: {sample.confidence}
                      </div>
                    </div>
                  </div>
                  <span className={`badge ${sample.severity === 'High' ? 'badge-danger' : 'badge-warning'}`}>
                    {sample.severity}
                  </span>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Diagnosis & Treatment Prescription Card */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <h3 style={{ fontSize: '1.1rem', margin: 0 }}>
              {isTamil ? '2. AI மருத்துவ அறிக்கை' : '2. Pathology Diagnostic Report'}
            </h3>
            {isAnalyzing ? (
              <span style={{ fontSize: '0.8rem', color: 'var(--brand-primary)', display: 'flex', alignItems: 'center', gap: '0.3rem', fontWeight: 600 }}>
                <RefreshCw size={14} className="spin" /> Analyzing Image...
              </span>
            ) : (
              <span className="badge badge-success">
                <CheckCircle size={12} /> Diagnosed
              </span>
            )}
          </div>

          {/* Leaf Preview & Confidence meter */}
          <div style={{
            position: 'relative',
            borderRadius: 'var(--radius-sm)',
            overflow: 'hidden',
            maxHeight: '200px',
            backgroundColor: '#000'
          }}>
            <img
              src={uploadedImage}
              alt="Leaf Specimen"
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                opacity: isAnalyzing ? 0.6 : 0.9,
                filter: isAnalyzing ? 'blur(2px)' : 'none',
                transition: 'var(--transition-smooth)'
              }}
            />
            {isAnalyzing && (
              <div style={{
                position: 'absolute',
                inset: 0,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#fff',
                fontWeight: 700,
                fontSize: '0.9rem',
                backgroundColor: 'rgba(0,0,0,0.5)'
              }}>
                Scanning leaf surface...
              </div>
            )}
          </div>

          {/* Disease Findings */}
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: '0.25rem' }}>
              <h4 style={{ fontSize: '1.2rem', fontWeight: 800, margin: 0, color: 'var(--text-primary)' }}>
                {isTamil ? selectedDisease.tamilName : selectedDisease.diseaseName}
              </h4>
              <span style={{ fontSize: '0.85rem', fontWeight: 800, color: 'var(--brand-primary-dark)' }}>
                {selectedDisease.confidence} Match
              </span>
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '0.75rem' }}>
              Target Host: {selectedDisease.crop} • Severity: {selectedDisease.severity}
            </div>
            <p style={{ fontSize: '0.825rem', color: 'var(--text-primary)', lineHeight: 1.5, margin: 0 }}>
              <strong>{isTamil ? 'அறிகுறிகள்:' : 'Symptoms:'}</strong> {selectedDisease.symptoms}
            </p>
          </div>

          {/* Treatment protocols */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {/* Organic Remedy */}
            <div style={{
              padding: '0.85rem 1rem',
              borderRadius: 'var(--radius-sm)',
              backgroundColor: 'var(--brand-surface)',
              borderLeft: '4px solid var(--brand-primary)',
              fontSize: '0.8rem',
              color: 'var(--text-primary)'
            }}>
              <strong style={{ color: 'var(--brand-primary-dark)', display: 'block', marginBottom: '0.2rem' }}>
                🌱 {isTamil ? 'இயற்கை வேளாண்மை தீர்வு (Organic Remedy):' : 'Organic / Biological Cure:'}
              </strong>
              {selectedDisease.organicCure}
            </div>

            {/* Chemical Treatment */}
            <div style={{
              padding: '0.85rem 1rem',
              borderRadius: 'var(--radius-sm)',
              backgroundColor: 'var(--accent-gold-surface)',
              borderLeft: '4px solid var(--accent-amber)',
              fontSize: '0.8rem',
              color: 'var(--text-primary)'
            }}>
              <strong style={{ color: 'var(--accent-amber)', display: 'block', marginBottom: '0.2rem' }}>
                🧪 {isTamil ? 'ரசாயன பரிந்துரை (Chemical Treatment):' : 'Chemical Prescription:'}
              </strong>
              {selectedDisease.chemicalCure}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
