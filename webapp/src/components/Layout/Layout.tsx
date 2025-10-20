import { ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  Home,
  Users,
  Shield,
  TrendingUp,
  History,
  Moon,
  Sun,
  Menu,
  GitCompare
} from 'lucide-react';

interface LayoutProps {
  children: ReactNode;
  theme: 'light' | 'dark';
  toggleTheme: () => void;
}

interface NavItem {
  name: string;
  path: string;
  icon: React.ElementType;
}

const navItems: NavItem[] = [
  { name: 'Dashboard', path: '/', icon: Home },
  { name: 'KvK Stats', path: '/governors', icon: Users },
  { name: 'Alliances', path: '/alliances', icon: Shield },
  { name: 'Trends', path: '/trends', icon: TrendingUp },
  { name: 'Scans', path: '/scans', icon: History },
  { name: 'Compare', path: '/compare', icon: GitCompare },
];

export default function Layout({ children, theme, toggleTheme }: LayoutProps) {
  const location = useLocation();

  const isActive = (path: string) => {
    if (path === '/') {
      return location.pathname === '/';
    }
    return location.pathname.startsWith(path);
  };

  return (
    <div className="min-h-screen bg-base-200">
      {/* Navbar with Top Navigation */}
      <div className="navbar bg-base-100 shadow-lg sticky top-0 z-50">
        <div className="navbar-start">
          <Link to="/" className="btn btn-ghost text-xl font-bold">
            <span className="text-primary">Rok</span>Tracker
          </Link>
        </div>

        {/* Desktop Navigation - Centered Tabs */}
        <div className="navbar-center hidden lg:flex">
          <ul className="menu menu-horizontal px-1 gap-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const active = isActive(item.path);

              return (
                <li key={item.path}>
                  <Link
                    to={item.path}
                    className={`flex items-center gap-2 ${
                      active ? 'active' : ''
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                    <span>{item.name}</span>
                  </Link>
                </li>
              );
            })}
          </ul>
        </div>

        {/* Mobile Navigation - Dropdown */}
        <div className="navbar-center lg:hidden">
          <div className="dropdown">
            <label tabIndex={0} className="btn btn-ghost">
              <Menu className="w-5 h-5" />
              Menu
            </label>
            <ul tabIndex={0} className="dropdown-content z-[1] menu p-2 shadow bg-base-100 rounded-box w-52 mt-3">
              {navItems.map((item) => {
                const Icon = item.icon;
                const active = isActive(item.path);

                return (
                  <li key={item.path}>
                    <Link
                      to={item.path}
                      className={`flex items-center gap-2 ${
                        active ? 'active' : ''
                      }`}
                    >
                      <Icon className="w-4 h-4" />
                      <span>{item.name}</span>
                    </Link>
                  </li>
                );
              })}
            </ul>
          </div>
        </div>

        <div className="navbar-end">
          <button
            onClick={toggleTheme}
            className="btn btn-ghost btn-circle"
            aria-label="Toggle theme"
          >
            {theme === 'light' ? (
              <Moon className="w-5 h-5" />
            ) : (
              <Sun className="w-5 h-5" />
            )}
          </button>
        </div>
      </div>

      {/* Main content without sidebar */}
      <main className="p-4 lg:p-6">
        {children}
      </main>

      {/* Footer info */}
      <footer className="footer footer-center p-4 bg-base-100 text-base-content border-t border-base-300 mt-auto">
        <div className="text-xs text-base-content/60">
          <p>RokTracker v1.0 | Real-time Kingdom Analytics</p>
        </div>
      </footer>
    </div>
  );
}
