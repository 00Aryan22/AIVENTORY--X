import { useEffect, useState } from 'react';
import { api } from '../api';
import { useAuth } from '../AuthContext';

export default function Sales() {
  const { isAdmin } = useAuth();
  const [sales, setSales] = useState([]);
  const [products, setProducts] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [productId, setProductId] = useState('');
  const [qty, setQty] = useState('1');
  const [customerId, setCustomerId] = useState('');
  const [paymentMode, setPaymentMode] = useState('cash');
  const [err, setErr] = useState('');
  const [msg, setMsg] = useState('');

  async function load() {
    const [s, p, c] = await Promise.all([
      api('/sales'),
      api('/products'),
      api('/customers'),
    ]);
    setSales(s);
    setProducts(p);
    setCustomers(c);
  }

  useEffect(() => {
    load().catch((e) => setErr(e.message));
  }, []);

  async function createSale(e) {
    e.preventDefault();
    setErr('');
    setMsg('');
    const product = products.find((p) => String(p.id) === productId);
    if (!product) {
      setErr('Select a product');
      return;
    }
    try {
      const body = {
        customer_id: customerId ? Number(customerId) : undefined,
        payment_mode: paymentMode,
        items: [
          {
            product_id: Number(productId),
            quantity: Number(qty),
            unit_price: Number(product.unit_price),
          },
        ],
      };
      const res = await api('/sales', { method: 'POST', body: JSON.stringify(body) });
      setMsg(`Sale ${res.invoice_no} created — stock deducted in DB.`);
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  async function remove(id) {
    if (!confirm('Delete sale and restore stock?')) return;
    try {
      await api(`/sales/${id}`, { method: 'DELETE' });
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  return (
    <>
      <h2>Sales</h2>
      <p className="hint">Both roles can create sales. Only Admin can delete.</p>
      {msg && <p className="success">{msg}</p>}
      {err && <p className="error">{err}</p>}

      <div className="card">
        <h3>New sale</h3>
        <form onSubmit={createSale} className="grid-2">
          <div className="form-row">
            <label>Product</label>
            <select value={productId} onChange={(e) => setProductId(e.target.value)} required>
              <option value="">Select…</option>
              {products.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} (stock: {p.stock_quantity})
                </option>
              ))}
            </select>
          </div>
          <div className="form-row">
            <label>Quantity</label>
            <input type="number" min="1" value={qty} onChange={(e) => setQty(e.target.value)} required />
          </div>
          <div className="form-row">
            <label>Customer (optional)</label>
            <select value={customerId} onChange={(e) => setCustomerId(e.target.value)}>
              <option value="">Walk-in</option>
              {customers.map((c) => (
                <option key={c.customer_id} value={c.customer_id}>
                  {c.name}
                </option>
              ))}
            </select>
          </div>
          <div className="form-row">
            <label>Payment</label>
            <select value={paymentMode} onChange={(e) => setPaymentMode(e.target.value)}>
              <option value="cash">Cash</option>
              <option value="card">Card</option>
              <option value="upi">UPI</option>
              <option value="credit">Credit</option>
            </select>
          </div>
          <button type="submit">Create sale</button>
        </form>
      </div>

      <div className="card">
        <table>
          <thead>
            <tr>
              <th>Invoice</th>
              <th>Total</th>
              <th>Payment</th>
              <th>Date</th>
              {isAdmin && <th></th>}
            </tr>
          </thead>
          <tbody>
            {sales.map((s) => (
              <tr key={s.sale_id}>
                <td>{s.invoice_no}</td>
                <td>₹{s.grand_total}</td>
                <td>{s.payment_mode}</td>
                <td>{s.sale_date ? new Date(s.sale_date).toLocaleString() : '—'}</td>
                {isAdmin && (
                  <td>
                    <button type="button" className="danger" onClick={() => remove(s.sale_id)}>
                      Delete
                    </button>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
