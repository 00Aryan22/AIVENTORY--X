import { useEffect, useState } from 'react';
import { api } from '../api';

export default function StockLogs() {
  const [logs, setLogs] = useState([]);
  const [err, setErr] = useState('');

  useEffect(() => {
    api('/stock-logs')
      .then(setLogs)
      .catch((e) => setErr(e.message));
  }, []);

  return (
    <>
      <h2>Stock movement log</h2>
      <p className="hint">Every sale, stock adjust, and PO receive is logged here (MySQL stock_logs table).</p>
      {err && <p className="error">{err}</p>}

      <div className="card">
        <table>
          <thead>
            <tr>
              <th>Time</th>
              <th>Product</th>
              <th>Change</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((log) => (
              <tr key={log.id}>
                <td>{log.timestamp ? new Date(log.timestamp).toLocaleString() : '—'}</td>
                <td>{log.product_name}</td>
                <td className={log.change >= 0 ? 'pos' : 'neg'}>
                  {log.change >= 0 ? `+${log.change}` : log.change}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {logs.length === 0 && <p className="hint">No stock movements yet.</p>}
      </div>
    </>
  );
}
