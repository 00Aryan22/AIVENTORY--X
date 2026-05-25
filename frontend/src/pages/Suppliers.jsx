import { useEffect, useState } from 'react';
import { api } from '../api';

export default function Suppliers() {
  const [items, setItems] = useState([]);
  const [form, setForm] = useState({ name: '', phone: '', email: '' });
  const [err, setErr] = useState('');

  async function load() {
    setItems(await api('/suppliers'));
  }

  useEffect(() => {
    load().catch((e) => setErr(e.message));
  }, []);

  async function add(e) {
    e.preventDefault();
    setErr('');
    try {
      await api('/suppliers', { method: 'POST', body: JSON.stringify(form) });
      setForm({ name: '', phone: '', email: '' });
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  async function remove(id) {
    if (!confirm('Delete supplier?')) return;
    try {
      await api(`/suppliers/${id}`, { method: 'DELETE' });
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  return (
    <>
      <h2>Suppliers (Admin only)</h2>
      {err && <p className="error">{err}</p>}

      <div className="card">
        <form onSubmit={add} className="grid-2">
          <div className="form-row">
            <label>Name</label>
            <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
          </div>
          <div className="form-row">
            <label>Phone</label>
            <input value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
          </div>
          <button type="submit">Add supplier</button>
        </form>
      </div>

      <div className="card">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Phone</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {items.map((s) => (
              <tr key={s.supplier_id}>
                <td>{s.supplier_id}</td>
                <td>{s.name}</td>
                <td>{s.phone || '—'}</td>
                <td>
                  <button type="button" className="danger" onClick={() => remove(s.supplier_id)}>
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
