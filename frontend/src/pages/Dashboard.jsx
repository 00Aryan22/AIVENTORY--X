import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api';
import { useAuth } from '../AuthContext';
import { IconBox, IconCart, IconTrend, IconAlert, IconUsers } from '../components/Icons';

export default function Dashboard() {
  const { user, isAdmin } = useAuth();
  const [stats, setStats] = useState(null);
  const [err, setErr] = useState('');

  useEffect(() => {
    api('/dashboard')
      .then(setStats)
      .catch((e) => setErr(e.message));
  }, []);

  if (err) {
    return (
      <div className="alert alert-error">
        {err}
        <p className="hint">Run backend: <code>cd backend && flask run</code></p>
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="page-loading">
        <div className="spinner" />
        <p>Loading dashboard…</p>
      </div>
    );
  }

  const cards = [
    { label: 'Products', value: stats.total_products, icon: IconBox, color: 'blue', link: '/products' },
    { label: 'Low stock', value: stats.low_stock_count, icon: IconAlert, color: 'amber', link: '/products', warn: stats.low_stock_count > 0 },
    { label: 'Customers', value: stats.total_customers, icon: IconUsers, color: 'cyan', link: '/customers' },
    { label: 'Sales today', value: stats.sales_today, icon: IconCart, color: 'green', link: '/sales' },
    { label: 'Revenue today', value: `₹${stats.revenue_today}`, icon: IconTrend, color: 'violet', link: '/sales' },
    { label: 'All-time revenue', value: `₹${stats.revenue_all_time}`, icon: IconTrend, color: 'indigo', link: '/sales' },
  ];

  if (isAdmin) {
    cards.push({
      label: 'Pending POs',
      value: stats.pending_purchase_orders,
      icon: IconBox,
      color: 'rose',
      link: '/purchase-orders',
    });
  }

  return (
    <div className="dashboard">
      <header className="page-header">
        <div>
          <h2>Good day, {user?.name?.split(' ')[0] || 'there'}</h2>
          <p className="page-sub">Here’s what’s happening in your inventory today</p>
        </div>
        <div className="header-actions">
          <Link to="/sales" className="btn-primary">+ New sale</Link>
          {isAdmin && <Link to="/products" className="btn-secondary">Add product</Link>}
        </div>
      </header>

      <div className="stat-grid">
        {cards.map((c) => {
          const Icon = c.icon;
          return (
            <Link key={c.label} to={c.link} className={`stat-card stat-${c.color} ${c.warn ? 'stat-warn' : ''}`}>
              <div className="stat-icon"><Icon /></div>
              <div className="stat-body">
                <span className="stat-label">{c.label}</span>
                <span className="stat-value">{c.value}</span>
              </div>
            </Link>
          );
        })}
      </div>

      <div className="dashboard-grid">
        {stats.low_stock_products?.length > 0 && (
          <div className="card card-highlight">
            <div className="card-head">
              <h3><IconAlert /> Low stock alert</h3>
              <Link to="/products" className="link-sm">View all →</Link>
            </div>
            <table>
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Stock</th>
                  <th>Reorder at</th>
                </tr>
              </thead>
              <tbody>
                {stats.low_stock_products.map((p) => (
                  <tr key={p.id}>
                    <td>{p.name}</td>
                    <td><span className="pill pill-warn">{p.stock_quantity}</span></td>
                    <td>{p.reorder_level}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        <div className="card">
          <div className="card-head">
            <h3><IconCart /> Recent sales</h3>
            <Link to="/sales" className="link-sm">All sales →</Link>
          </div>
          {stats.recent_sales?.length === 0 ? (
            <div className="empty-state">
              <p>No sales yet</p>
              <Link to="/sales" className="btn-primary btn-sm">Create first sale</Link>
            </div>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>Invoice</th>
                  <th>Total</th>
                  <th>Date</th>
                </tr>
              </thead>
              <tbody>
                {stats.recent_sales.map((s) => (
                  <tr key={s.sale_id}>
                    <td><code className="invoice">{s.invoice_no}</code></td>
                    <td className="amount">₹{s.grand_total}</td>
                    <td className="muted-cell">
                      {s.sale_date ? new Date(s.sale_date).toLocaleString() : '—'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  );
}
