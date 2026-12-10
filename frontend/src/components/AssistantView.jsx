import React, { useState } from 'react';
import {
  Bot,
  Send,
  Sparkles,
  User,
  HelpCircle,
  Lightbulb,
  MessageSquare
} from 'lucide-react';
import { assistantPredefinedPrompts } from '../data/mockData';

export default function AssistantView({ language }) {
  const isTamil = language === 'ta';

  const [messages, setMessages] = useState([
    {
      sender: 'bot',
      text: isTamil
        ? 'வணக்கம் கார்த்திகேயன்! நான் உங்கள் AI வேளாண் ஆலோசகர். பயிர் பாதுகாப்பு, உர பரிந்துரை, அரசு மானியங்கள் அல்லது வானிலை ஆலோசனைகள் பற்றி என்னிடம் கேளுங்கள்.'
        : 'Vanakkam Karthikeyan! I am your AI Agronomist Assistant. Ask me anything about crop nutrition, pest diagnosis, TNAU advisories, or government subsidies (PMKSY).'
    }
  ]);
  const [inputText, setInputText] = useState('');
  const [isTyping, setIsTyping] = useState(false);

  const handleSendPrompt = (promptObj) => {
    const userQ = isTamil ? promptObj.ta : promptObj.en;
    const botA = isTamil ? promptObj.responseTa : promptObj.responseEn;

    setMessages(prev => [...prev, { sender: 'user', text: userQ }]);
    setIsTyping(true);

    setTimeout(() => {
      setMessages(prev => [...prev, { sender: 'bot', text: botA }]);
      setIsTyping(false);
    }, 600);
  };

  const handleCustomSubmit = (e) => {
    e.preventDefault();
    if (!inputText.trim()) return;

    const query = inputText;
    setMessages(prev => [...prev, { sender: 'user', text: query }]);
    setInputText('');
    setIsTyping(true);

    setTimeout(() => {
      let reply = isTamil
        ? `உங்கள் கேள்விக்கு நன்றி: "${query}". உங்கள் பண்ணை நில விவரங்கள் (மண் வகை: செம்மண்/கரிசல், பகுதி: பொள்ளாச்சி) அடிப்படையில், போதுமான இயற்கை எரு இட்டு, வேப்பம் புண்ணாக்கு கலப்பது பயிர் விளைச்சலை மேம்படுத்தும். மேலும் தேவைப்பட்டால் வட்டார வேளாண்மை அலுவலரை அணுகலாம்.`
        : `Based on your farm profile in Pollachi with Red Loamy soil, we advise balancing soil organic carbon with composted coir pith and foliar micronutrient mixture (TNAU Micro-nutrient booster @ 2.5 kg/acre). Regular soil testing every 2 seasons is strongly recommended.`;

      setMessages(prev => [...prev, { sender: 'bot', text: reply }]);
      setIsTyping(false);
    }, 800);
  };

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem', height: 'calc(100vh - 120px)' }}>
      {/* Top Header */}
      <div style={{
        background: 'linear-gradient(135deg, #065f46, #047857)',
        borderRadius: 'var(--radius-lg)',
        padding: '1.25rem 1.75rem',
        color: '#ffffff',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexShrink: 0
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <div style={{
            width: '42px',
            height: '42px',
            borderRadius: '12px',
            backgroundColor: 'rgba(255, 255, 255, 0.2)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: '#ffffff'
          }}>
            <Bot size={24} />
          </div>
          <div>
            <h2 style={{ fontSize: '1.25rem', fontWeight: 800, margin: 0, color: '#ffffff' }}>
              {isTamil ? 'AI வேளாண் விஞ்ஞானி' : 'AI Agronomy Advisory Chat'}
            </h2>
            <div style={{ fontSize: '0.75rem', opacity: 0.9 }}>
              Trained on TNAU Agronomy Database, ICAR Research & Local Field Conditions
            </div>
          </div>
        </div>
        <span className="badge badge-success" style={{ backgroundColor: 'rgba(255, 255, 255, 0.2)', color: '#ffffff' }}>
          Online 24/7
        </span>
      </div>

      {/* Suggested Quick Question Pills */}
      <div style={{ flexShrink: 0 }}>
        <div style={{ fontSize: '0.75rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.4rem', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
          <Lightbulb size={13} color="var(--accent-amber)" />
          <span>{isTamil ? 'அடிக்கடி கேட்கப்படும் விவசாய கேள்விகள்:' : 'Quick Suggested Questions:'}</span>
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
          {assistantPredefinedPrompts.map((p, idx) => (
            <button
              key={idx}
              onClick={() => handleSendPrompt(p)}
              style={{
                padding: '0.35rem 0.75rem',
                borderRadius: 'var(--radius-full)',
                backgroundColor: 'var(--bg-surface)',
                border: '1px solid var(--border-subtle)',
                color: 'var(--text-primary)',
                fontSize: '0.75rem',
                cursor: 'pointer',
                textAlign: 'left',
                transition: 'var(--transition-smooth)'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.borderColor = 'var(--brand-primary)';
                e.currentTarget.style.backgroundColor = 'var(--brand-surface)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.borderColor = 'var(--border-subtle)';
                e.currentTarget.style.backgroundColor = 'var(--bg-surface)';
              }}
            >
              {isTamil ? p.ta : p.en}
            </button>
          ))}
        </div>
      </div>

      {/* Chat Messages Box */}
      <div className="card" style={{
        flex: 1,
        overflowY: 'auto',
        display: 'flex',
        flexDirection: 'column',
        gap: '1rem',
        padding: '1.25rem'
      }}>
        {messages.map((m, idx) => (
          <div
            key={idx}
            style={{
              display: 'flex',
              gap: '0.75rem',
              alignSelf: m.sender === 'user' ? 'flex-end' : 'flex-start',
              maxWidth: '80%'
            }}
          >
            {m.sender === 'bot' && (
              <div style={{
                width: '32px',
                height: '32px',
                borderRadius: '50%',
                backgroundColor: 'var(--brand-primary)',
                color: '#ffffff',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                flexShrink: 0
              }}>
                <Bot size={18} />
              </div>
            )}

            <div style={{
              padding: '0.85rem 1.15rem',
              borderRadius: 'var(--radius-md)',
              backgroundColor: m.sender === 'user' ? 'var(--brand-primary)' : 'var(--bg-surface-elevated)',
              color: m.sender === 'user' ? '#ffffff' : 'var(--text-primary)',
              border: m.sender === 'user' ? 'none' : '1px solid var(--border-subtle)',
              fontSize: '0.875rem',
              lineHeight: 1.5,
              boxShadow: '0 2px 8px rgba(0,0,0,0.04)'
            }}>
              {m.text}
            </div>

            {m.sender === 'user' && (
              <div style={{
                width: '32px',
                height: '32px',
                borderRadius: '50%',
                backgroundColor: '#059669',
                color: '#ffffff',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                flexShrink: 0,
                fontWeight: 700,
                fontSize: '0.75rem'
              }}>
                KR
              </div>
            )}
          </div>
        ))}

        {isTyping && (
          <div style={{ display: 'flex', gap: '0.75rem', alignSelf: 'flex-start' }}>
            <div style={{
              width: '32px',
              height: '32px',
              borderRadius: '50%',
              backgroundColor: 'var(--brand-primary)',
              color: '#ffffff',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              <Bot size={18} />
            </div>
            <div style={{
              padding: '0.75rem 1rem',
              borderRadius: 'var(--radius-md)',
              backgroundColor: 'var(--bg-surface-elevated)',
              fontSize: '0.85rem',
              color: 'var(--text-secondary)'
            }}>
              Consulting agronomy database...
            </div>
          </div>
        )}
      </div>

      {/* Input box */}
      <form onSubmit={handleCustomSubmit} style={{ display: 'flex', gap: '0.75rem', flexShrink: 0 }}>
        <input
          type="text"
          className="input"
          placeholder={isTamil ? "உங்கள் விவசாய சந்தேகத்தை இங்கே டைப் செய்யுங்கள்..." : "Ask about pest control, fertilizers, sowing calendar..."}
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          style={{ padding: '0.85rem 1.25rem', fontSize: '0.9rem' }}
        />
        <button type="submit" className="btn btn-primary" style={{ padding: '0 1.5rem' }}>
          <Send size={18} />
          <span>{isTamil ? 'அனுப்புக' : 'Ask AI'}</span>
        </button>
      </form>
    </div>
  );
}
