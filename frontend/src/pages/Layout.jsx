import { NavLink, Outlet } from 'react-router-dom';
import { useAuth } from '../AuthContext';
import { IconBox, IconGrid, IconUsers, IconCart, IconTrend } from '../components/Icons';

const NAV = [
  { to: '/', label: 'Dashboard', icon: IconGrid, end: true },
  { to: '/products', label: 'Products', icon: IconBox },
  { to: '/categories', label: 'Categories', icon: IconGrid },
  { to: '/customers', label: 'Customers', icon: IconUsers },
  { to: '/sales', label: 'Sales', icon: IconCart },
  { to: '/stock-logs', label: 'Stock log', icon: IconTrend },
];

const ADMIN_NAV = [
  { to: '/suppliers', label: 'Suppliers', icon: IconUsers },
  { to: '/purchase-orders', label: 'Purchase orders', icon: IconBox },
  { to: '/users', label: 'Users', icon: IconUsers },
];

export default function Layout() {
  const { user, logout, isAdmin } = useAuth();

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="sidebar-brand">
          <div className="brand-mark sm">A</div>
          <span>AIventory-X</span>
        </div>

        <nav className="sidebar-nav">
          <span className="nav-section">Main</span>
          {NAV.map(({ to, label, icon: Icon, end }) => (
            <NavLink key={to} to={to} end={end} className="nav-item">
              <Icon />
              <span>{label}</span>
            </NavLink>
          ))}
          {isAdmin && (
            <>
              <span className="nav-section">Admin</span>
              {ADMIN_NAV.map(({ to, label, icon: Icon }) => (
                <NavLink key={to} to={to} className="nav-item">
                  <Icon />
                  <span>{label}</span>
                </NavLink>
              ))}
            </>
          )}
        </nav>

        <div className="sidebar-footer">
          <div className="user-chip">
            <div className="user-avatar">{user?.name?.[0] || '?'}</div>
            <div>
              <div className="user-name">{user?.name}</div>
              <span className={`badge ${user?.role}`}>{user?.role}</span>
            </div>
          </div>
          <button type="button" className="btn-ghost btn-block" onClick={logout}>
            Logout
          </button>
        </div>
      </aside>

      <main className="main">
        <Outlet />
      </main>
    </div>
  );
}
