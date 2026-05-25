import { useEffect, useState } from 'react';
import { api } from '../api';
import { useAuth } from '../AuthContext';

const empty = {
  name: '',
  sku: '',
  category_id: '',
  unit_price: '',
  cost_price: '',
  stock_quantity: '0',
  reorder_level: '10',
  description: '',
};

export default function Products() {
  const { isAdmin } = useAuth();
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [form, setForm] = useState(empty);
  const [editId, setEditId] = useState(null);
  const [editForm, setEditForm] = useState(null);
  const [stockId, setStockId] = useState('');
  const [stockChange, setStockChange] = useState('');
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');

  async function load() {
    const [p, c] = await Promise.all([api('/products'), api('/categories')]);
    setProducts(p);
    setCategories(c);
  }

  useEffect(() => {
    load().catch((e) => setErr(e.message));
  }, []);

  async function save(e) {
    e.preventDefault();
    setErr('');
    setMsg('');
    try {
      const body = {
        ...form,
        category_id: Number(form.category_id),
        unit_price: Number(form.unit_price),
        cost_price: Number(form.cost_price),
        stock_quantity: Number(form.stock_quantity),
        reorder_level: Number(form.reorder_level),
      };
      await api('/products', { method: 'POST', body: JSON.stringify(body) });
      setForm(empty);
      setMsg('Product added — check MySQL products table.');
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  function startEdit(p) {
    setEditId(p.id);
    setEditForm({
      name: p.name,
      unit_price: p.unit_price,
      cost_price: p.cost_price,
      reorder_level: String(p.reorder_level),
      stock_quantity: String(p.stock_quantity),
    });
  }

  async function saveEdit(e) {
    e.preventDefault();
    try {
      await api(`/products/${editId}`, {
        method: 'PUT',
        body: JSON.stringify({
          name: editForm.name,
          unit_price: Number(editForm.unit_price),
          cost_price: Number(editForm.cost_price),
          reorder_level: Number(editForm.reorder_level),
          stock_quantity: Number(editForm.stock_quantity),
        }),
      });
      setEditId(null);
      setMsg('Product updated in database.');
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  async function remove(id) {
    if (!confirm('Delete this product?')) return;
    try {
      await api(`/products/${id}`, { method: 'DELETE' });
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  async function adjustStock(e) {
    e.preventDefault();
    setErr('');
    try {
      await api('/stock', {
        method: 'POST',
        body: JSON.stringify({ product_id: Number(stockId), change: Number(stockChange) }),
      });
      setMsg('Stock updated in database.');
      setStockId('');
      setStockChange('');
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  return (
    <>
      <h2>Products</h2>
      <p className="hint">
        {isAdmin ? 'Admin: full CRUD. Staff: view + stock adjust.' : 'Staff: view and adjust stock.'}
      </p>
      {msg && <p className="success">{msg}</p>}
      {err && <p className="error">{err}</p>}

      <div className="card">
        <h3>Adjust stock</h3>
        <form onSubmit={adjustStock} className="grid-2">
          <div className="form-row">
            <label>Product</label>
            <select value={stockId} onChange={(e) => setStockId(e.target.value)} required>
              <option value="">Select…</option>
              {products.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} (stock: {p.stock_quantity})
                </option>
              ))}
            </select>
          </div>
          <div className="form-row">
            <label>Change (+/-)</label>
            <input value={stockChange} onChange={(e) => setStockChange(e.target.value)} required />
          </div>
          <button type="submit">Update stock</button>
        </form>
      </div>

      {isAdmin && (
        <div className="card">
          <h3>Add product</h3>
          <form onSubmit={save}>
            <div className="grid-2">
              <div className="form-row">
                <label>Name</label>
                <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
              </div>
              <div className="form-row">
                <label>SKU</label>
                <input value={form.sku} onChange={(e) => setForm({ ...form, sku: e.target.value })} required />
              </div>
              <div className="form-row">
                <label>Category</label>
                <select value={form.category_id} onChange={(e) => setForm({ ...form, category_id: e.target.value })} required>
                  <option value="">Select…</option>
                  {categories.map((c) => (
                    <option key={c.category_id} value={c.category_id}>{c.name}</option>
                  ))}
                </select>
              </div>
              <div className="form-row">
                <label>Unit price</label>
                <input value={form.unit_price} onChange={(e) => setForm({ ...form, unit_price: e.target.value })} required />
              </div>
              <div className="form-row">
                <label>Cost price</label>
                <input value={form.cost_price} onChange={(e) => setForm({ ...form, cost_price: e.target.value })} required />
              </div>
              <div className="form-row">
                <label>Initial stock</label>
                <input value={form.stock_quantity} onChange={(e) => setForm({ ...form, stock_quantity: e.target.value })} />
              </div>
            </div>
            <button type="submit">Add product</button>
          </form>
        </div>
      )}

      <div className="card">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>SKU</th>
              <th>Stock</th>
              <th>Price</th>
              {isAdmin && <th>Actions</th>}
            </tr>
          </thead>
          <tbody>
            {products.map((p) => (
              <tr key={p.id} className={p.stock_quantity <= p.reorder_level ? 'low-row' : ''}>
                <td>{p.id}</td>
                <td>{p.name}</td>
                <td>{p.sku}</td>
                <td>{p.stock_quantity}</td>
                <td>₹{p.unit_price}</td>
                {isAdmin && (
                  <td className="actions">
                    <button type="button" className="secondary" onClick={() => startEdit(p)}>Edit</button>
                    <button type="button" className="danger" onClick={() => remove(p.id)}>Delete</button>
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {editId && editForm && (
        <div className="modal-backdrop" onClick={() => setEditId(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <h3>Edit product #{editId}</h3>
            <form onSubmit={saveEdit}>
              <div className="form-row">
                <label>Name</label>
                <input value={editForm.name} onChange={(e) => setEditForm({ ...editForm, name: e.target.value })} required />
              </div>
              <div className="form-row">
                <label>Unit price</label>
                <input value={editForm.unit_price} onChange={(e) => setEditForm({ ...editForm, unit_price: e.target.value })} />
              </div>
              <div className="form-row">
                <label>Cost price</label>
                <input value={editForm.cost_price} onChange={(e) => setEditForm({ ...editForm, cost_price: e.target.value })} />
              </div>
              <div className="form-row">
                <label>Stock</label>
                <input value={editForm.stock_quantity} onChange={(e) => setEditForm({ ...editForm, stock_quantity: e.target.value })} />
              </div>
              <div className="form-row">
                <label>Reorder level</label>
                <input value={editForm.reorder_level} onChange={(e) => setEditForm({ ...editForm, reorder_level: e.target.value })} />
              </div>
              <div className="actions">
                <button type="submit">Save</button>
                <button type="button" className="secondary" onClick={() => setEditId(null)}>Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </>
  );
}
