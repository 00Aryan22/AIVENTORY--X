import { useEffect, useState } from 'react';
import { api } from '../api';

export default function PurchaseOrders() {
  const [orders, setOrders] = useState([]);
  const [suppliers, setSuppliers] = useState([]);
  const [products, setProducts] = useState([]);
  const [form, setForm] = useState({ supplier_id: '', product_id: '', quantity: '10', unit_cost: '' });
  const [err, setErr] = useState('');
  const [msg, setMsg] = useState('');

  async function load() {
    const [o, s, p] = await Promise.all([
      api('/purchase-orders'),
      api('/suppliers'),
      api('/products'),
    ]);
    setOrders(o);
    setSuppliers(s);
    setProducts(p);
  }

  useEffect(() => {
    load().catch((e) => setErr(e.message));
  }, []);

  async function create(e) {
    e.preventDefault();
    setErr('');
    setMsg('');
    try {
      await api('/purchase-orders', {
        method: 'POST',
        body: JSON.stringify({
          supplier_id: Number(form.supplier_id),
          product_id: Number(form.product_id),
          quantity: Number(form.quantity),
          unit_cost: Number(form.unit_cost),
        }),
      });
      setMsg('Purchase order created.');
      setForm({ supplier_id: '', product_id: '', quantity: '10', unit_cost: '' });
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  async function receive(poId) {
    try {
      await api(`/purchase-orders/${poId}/receive`, { method: 'POST' });
      setMsg('Received — stock added to product in MySQL.');
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  async function cancel(poId) {
    try {
      await api(`/purchase-orders/${poId}`, {
        method: 'PUT',
        body: JSON.stringify({ status: 'cancelled' }),
      });
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  async function remove(poId) {
    if (!confirm('Delete this purchase order?')) return;
    try {
      await api(`/purchase-orders/${poId}`, { method: 'DELETE' });
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  const supplierName = (id) => suppliers.find((s) => s.supplier_id === id)?.name || id;
  const productName = (id) => products.find((p) => p.id === id)?.name || id;

  return (
    <>
      <h2>Purchase orders (Admin)</h2>
      <p className="hint">Receive a PO to add stock — visible in products & stock_logs tables.</p>
      {msg && <p className="success">{msg}</p>}
      {err && <p className="error">{err}</p>}

      <div className="card">
        <h3>New purchase order</h3>
        <form onSubmit={create} className="grid-2">
          <div className="form-row">
            <label>Supplier</label>
            <select value={form.supplier_id} onChange={(e) => setForm({ ...form, supplier_id: e.target.value })} required>
              <option value="">Select…</option>
              {suppliers.map((s) => (
                <option key={s.supplier_id} value={s.supplier_id}>{s.name}</option>
              ))}
            </select>
          </div>
          <div className="form-row">
            <label>Product</label>
            <select value={form.product_id} onChange={(e) => setForm({ ...form, product_id: e.target.value })} required>
              <option value="">Select…</option>
              {products.map((p) => (
                <option key={p.id} value={p.id}>{p.name}</option>
              ))}
            </select>
          </div>
          <div className="form-row">
            <label>Quantity</label>
            <input type="number" min="1" value={form.quantity} onChange={(e) => setForm({ ...form, quantity: e.target.value })} required />
          </div>
          <div className="form-row">
            <label>Unit cost (₹)</label>
            <input value={form.unit_cost} onChange={(e) => setForm({ ...form, unit_cost: e.target.value })} required />
          </div>
          <button type="submit">Create PO</button>
        </form>
      </div>

      <div className="card">
        <table>
          <thead>
            <tr>
              <th>PO#</th>
              <th>Supplier</th>
              <th>Product</th>
              <th>Qty</th>
              <th>Total</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {orders.map((po) => (
              <tr key={po.po_id}>
                <td>{po.po_id}</td>
                <td>{supplierName(po.supplier_id)}</td>
                <td>{productName(po.product_id)}</td>
                <td>{po.quantity}</td>
                <td>₹{po.total_cost}</td>
                <td><span className={`badge status-${po.status}`}>{po.status}</span></td>
                <td className="actions">
                  {po.status === 'pending' && (
                    <>
                      <button type="button" onClick={() => receive(po.po_id)}>Receive</button>
                      <button type="button" className="secondary" onClick={() => cancel(po.po_id)}>Cancel</button>
                      <button type="button" className="danger" onClick={() => remove(po.po_id)}>Delete</button>
                    </>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
