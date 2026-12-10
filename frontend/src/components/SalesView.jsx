import React, { useState } from 'react';
import {
  ReceiptText,
  Plus,
  Download,
  CheckCircle,
  Clock,
  Printer,
  X,
  FileCheck,
  Building
} from 'lucide-react';
import { recentSales } from '../data/mockData';

export default function SalesView({ language, farmerProfile }) {
  const isTamil = language === 'ta';
  const [sales, setSales] = useState(recentSales);
  const [showAddModal, setShowAddModal] = useState(false);
  const [selectedInvoice, setSelectedInvoice] = useState(null);

  const [newSale, setNewSale] = useState({
    buyer: '',
    crop: 'Ponni Paddy',
    quantity: '1,000 kg',
    amount: '₹35,000',
    date: new Date().toISOString().split('T')[0],
    status: 'Paid'
  });

  const handleAddSale = (e) => {
    e.preventDefault();
    if (!newSale.buyer) return;

    const created = {
      ...newSale,
      id: `INV-2024-00${sales.length + 1}`
    };

    setSales([created, ...sales]);
    setShowAddModal(false);
    setNewSale({
      buyer: '',
      crop: 'Ponni Paddy',
      quantity: '1,000 kg',
      amount: '₹35,000',
      date: new Date().toISOString().split('T')[0],
      status: 'Paid'
    });
  };

  return (
    <div className="animate-fade-in" style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {/* Top Banner */}
      <div style={{
        background: 'linear-gradient(135deg, #1e3a8a, #2563eb)',
        borderRadius: 'var(--radius-lg)',
        padding: '1.75rem 2rem',
        color: '#ffffff',
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'space-between',
        alignItems: 'center',
        gap: '1rem',
        boxShadow: '0 8px 25px -5px rgba(37, 99, 235, 0.35)'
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
            <ReceiptText size={14} />
            <span>Farmer Producer Org (FPO) & B2B Sales Ledger</span>
          </div>
          <h2 style={{ fontSize: '1.6rem', fontWeight: 800, margin: '0 0 0.3rem 0', color: '#ffffff' }}>
            {isTamil ? 'விளைபொருள் விற்பனை & பில்கள்' : 'Sales Records & Invoicing Hub'}
          </h2>
          <p style={{ margin: 0, opacity: 0.9, fontSize: '0.875rem' }}>
            {isTamil
              ? 'கொள்முதலாளர்கள், விற்பனை விவரங்கள், ஜிஎஸ்டி ரசீதுகள் மற்றும் பண வரவு மேலாண்மை.'
              : 'Generate automated buyer bills, track payment clearance, and download official invoices.'
            }
          </p>
        </div>

        <button
          className="btn"
          onClick={() => setShowAddModal(true)}
          style={{
            backgroundColor: '#ffffff',
            color: '#1e3a8a',
            fontWeight: 700,
            boxShadow: '0 4px 12px rgba(0,0,0,0.1)'
          }}
        >
          <Plus size={18} color="#2563eb" />
          <span>{isTamil ? 'புதிய விற்பனை ரசீது' : 'Create Sales Invoice'}</span>
        </button>
      </div>

      {/* KPI Cards */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))',
        gap: '1.25rem'
      }}>
        <div className="card">
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{isTamil ? 'மொத்த விற்பனை' : 'Total Billed Amount'}</div>
          <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--text-primary)' }}>₹10,10,600</div>
          <div style={{ fontSize: '0.75rem', color: 'var(--brand-primary-dark)', fontWeight: 600 }}>4 Orders Processed</div>
        </div>

        <div className="card">
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{isTamil ? 'பெறப்பட்ட தொகை' : 'Cleared Payments'}</div>
          <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--status-success)' }}>₹8,54,600</div>
          <div style={{ fontSize: '0.75rem', color: 'var(--status-success)', fontWeight: 600 }}>Direct to SBI Farm Account</div>
        </div>

        <div className="card">
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{isTamil ? 'நிலுவை தொகை' : 'Pending Clearance'}</div>
          <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--accent-amber)' }}>₹1,56,000</div>
          <div style={{ fontSize: '0.75rem', color: 'var(--accent-amber)', fontWeight: 600 }}>ITC Agri Division (Due in 5 days)</div>
        </div>
      </div>

      {/* Sales Invoices Table */}
      <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <h3 style={{ fontSize: '1.1rem', margin: 0 }}>
          {isTamil ? 'விற்பனை பதிவேடு' : 'Recent Transaction History'}
        </h3>

        <div className="data-table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Invoice #</th>
                <th>{isTamil ? 'கொள்முதலாளர்' : 'Buyer'}</th>
                <th>{isTamil ? 'பயிர் & அளவு' : 'Crop & Quantity'}</th>
                <th>{isTamil ? 'தொகை' : 'Total Amount'}</th>
                <th>{isTamil ? 'தேதி' : 'Date'}</th>
                <th>{isTamil ? 'நிலை' : 'Status'}</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {sales.map((item) => (
                <tr key={item.id}>
                  <td>
                    <span style={{ fontWeight: 700, color: 'var(--brand-primary-dark)' }}>{item.id}</span>
                  </td>
                  <td>
                    <div style={{ fontWeight: 600 }}>{item.buyer}</div>
                  </td>
                  <td>
                    <div>{item.crop}</div>
                    <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{item.quantity}</div>
                  </td>
                  <td>
                    <div style={{ fontWeight: 800 }}>{item.amount}</div>
                  </td>
                  <td>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>{item.date}</div>
                  </td>
                  <td>
                    <span className={`badge ${item.status === 'Paid' ? 'badge-success' : 'badge-warning'}`}>
                      {item.status}
                    </span>
                  </td>
                  <td>
                    <button
                      className="btn btn-secondary"
                      style={{ padding: '0.35rem 0.65rem', fontSize: '0.75rem' }}
                      onClick={() => setSelectedInvoice(item)}
                    >
                      <Printer size={13} />
                      <span>View Receipt</span>
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Invoice Receipt Modal */}
      {selectedInvoice && (
        <div style={{
          position: 'fixed',
          inset: 0,
          backgroundColor: 'rgba(0,0,0,0.6)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 100,
          padding: '1rem',
          backdropFilter: 'blur(4px)'
        }}>
          <div className="card card-elevated" style={{ width: '100%', maxWidth: '480px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <FileCheck size={22} color="var(--brand-primary)" />
                <h3 style={{ margin: 0, fontSize: '1.15rem' }}>Official Farm Invoice</h3>
              </div>
              <button className="btn-icon" onClick={() => setSelectedInvoice(null)}>
                <X size={18} />
              </button>
            </div>

            <div style={{
              padding: '1.25rem',
              border: '1px solid var(--border-subtle)',
              borderRadius: 'var(--radius-sm)',
              backgroundColor: 'var(--bg-surface-elevated)',
              display: 'flex',
              flexDirection: 'column',
              gap: '0.85rem',
              fontSize: '0.85rem'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid var(--border-subtle)', paddingBottom: '0.5rem' }}>
                <div>
                  <strong>{farmerProfile.farmName}</strong>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{farmerProfile.location}</div>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <div style={{ fontWeight: 700, color: 'var(--brand-primary-dark)' }}>{selectedInvoice.id}</div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{selectedInvoice.date}</div>
                </div>
              </div>

              <div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Billed To:</div>
                <div style={{ fontWeight: 700 }}>{selectedInvoice.buyer}</div>
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                <span>Item: <strong>{selectedInvoice.crop}</strong></span>
                <span>Qty: <strong>{selectedInvoice.quantity}</strong></span>
              </div>

              <div style={{
                display: 'flex',
                justifyContent: 'space-between',
                paddingTop: '0.75rem',
                borderTop: '2px dashed var(--border-subtle)',
                fontSize: '1.1rem',
                fontWeight: 800
              }}>
                <span>Total Amount:</span>
                <span style={{ color: 'var(--brand-primary-dark)' }}>{selectedInvoice.amount}</span>
              </div>

              <div style={{ textAlign: 'center', marginTop: '0.5rem' }}>
                <span className={`badge ${selectedInvoice.status === 'Paid' ? 'badge-success' : 'badge-warning'}`}>
                  Payment Status: {selectedInvoice.status}
                </span>
              </div>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '1.25rem' }}>
              <button className="btn btn-secondary" onClick={() => setSelectedInvoice(null)}>
                Close
              </button>
              <button className="btn btn-primary" onClick={() => alert('Invoice receipt sent to printer!')}>
                <Printer size={16} /> Print / Save PDF
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Create Sale Modal */}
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
          <div className="card card-elevated" style={{ width: '100%', maxWidth: '480px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
              <h3 style={{ margin: 0, fontSize: '1.2rem' }}>
                {isTamil ? 'புதிய விற்பனை பதிவு' : 'Create Sales Invoice'}
              </h3>
              <button className="btn-icon" onClick={() => setShowAddModal(false)}>
                <X size={18} />
              </button>
            </div>

            <form onSubmit={handleAddSale} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              <div>
                <label style={{ fontSize: '0.8rem', fontWeight: 600, display: 'block', marginBottom: '0.3rem' }}>
                  {isTamil ? 'கொள்முதலாளர் பெயர் (Buyer Company)' : 'Buyer Name'}
                </label>
                <input
                  type="text"
                  className="input"
                  placeholder="e.g. Reliance Fresh, Local FPO"
                  value={newSale.buyer}
                  onChange={(e) => setNewSale({ ...newSale, buyer: e.target.value })}
                  required
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
                <div>
                  <label style={{ fontSize: '0.8rem', fontWeight: 600, display: 'block', marginBottom: '0.3rem' }}>
                    {isTamil ? 'விற்பனை பயிர்' : 'Crop Sold'}
                  </label>
                  <input
                    type="text"
                    className="input"
                    value={newSale.crop}
                    onChange={(e) => setNewSale({ ...newSale, crop: e.target.value })}
                  />
                </div>
                <div>
                  <label style={{ fontSize: '0.8rem', fontWeight: 600, display: 'block', marginBottom: '0.3rem' }}>
                    {isTamil ? 'அளவு' : 'Quantity'}
                  </label>
                  <input
                    type="text"
                    className="input"
                    value={newSale.quantity}
                    onChange={(e) => setNewSale({ ...newSale, quantity: e.target.value })}
                  />
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem' }}>
                <div>
                  <label style={{ fontSize: '0.8rem', fontWeight: 600, display: 'block', marginBottom: '0.3rem' }}>
                    {isTamil ? 'தொகை' : 'Total Amount'}
                  </label>
                  <input
                    type="text"
                    className="input"
                    value={newSale.amount}
                    onChange={(e) => setNewSale({ ...newSale, amount: e.target.value })}
                  />
                </div>
                <div>
                  <label style={{ fontSize: '0.8rem', fontWeight: 600, display: 'block', marginBottom: '0.3rem' }}>
                    {isTamil ? 'நிலை' : 'Payment Status'}
                  </label>
                  <select
                    className="select"
                    value={newSale.status}
                    onChange={(e) => setNewSale({ ...newSale, status: e.target.value })}
                  >
                    <option value="Paid">Paid</option>
                    <option value="Pending Clearance">Pending Clearance</option>
                  </select>
                </div>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '0.75rem' }}>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => setShowAddModal(false)}
                >
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary">
                  Generate Bill
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
