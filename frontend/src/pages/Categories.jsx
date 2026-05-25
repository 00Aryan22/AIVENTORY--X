import { useEffect, useState } from 'react';
import { api } from '../api';
import { useAuth } from '../AuthContext';

export default function Categories() {
  const { isAdmin } = useAuth();
  const [items, setItems] = useState([]);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [err, setErr] = useState('');

  async function load() {
    setItems(await api('/categories'));
  }

  useEffect(() => {
    load().catch((e) => setErr(e.message));
  }, []);

  async function add(e) {
    e.preventDefault();
    setErr('');
    try {
      await api('/categories', { method: 'POST', body: JSON.stringify({ name, description }) });
      setName('');
      setDescription('');
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  async function remove(id) {
    if (!confirm('Delete category?')) return;
    try {
      await api(`/categories/${id}`, { method: 'DELETE' });
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  return (
    <>
      <h2>Categories</h2>
      <p className="hint">{isAdmin ? 'Admin can add/delete. Staff can view only.' : 'View only.'}</p>
      {err && <p className="error">{err}</p>}

      {isAdmin && (
        <div className="card">
          <form onSubmit={add} className="grid-2">
            <div className="form-row">
              <label>Name</label>
              <input value={name} onChange={(e) => setName(e.target.value)} required />
            </div>
            <div className="form-row">
              <label>Description</label>
              <input value={description} onChange={(e) => setDescription(e.target.value)} />
            </div>
            <button type="submit">Add category</button>
          </form>
        </div>
      )}

      <div className="card">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Description</th>
              {isAdmin && <th></th>}
            </tr>
          </thead>
          <tbody>
            {items.map((c) => (
              <tr key={c.category_id}>
                <td>{c.category_id}</td>
                <td>{c.name}</td>
                <td>{c.description || '—'}</td>
                {isAdmin && (
                  <td>
                    <button type="button" className="danger" onClick={() => remove(c.category_id)}>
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
