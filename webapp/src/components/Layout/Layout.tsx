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
  { name: 'Governors', path: '/governors', icon: Users },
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
      {/* Navbar */}
      <div className="navbar bg-base-100 shadow-lg">
        <div className="flex-none lg:hidden">
          <label htmlFor="drawer" className="btn btn-square btn-ghost">
            <Menu className="w-5 h-5" />
          </label>
        </div>
        <div className="flex-1">
          <Link to="/" className="btn btn-ghost text-xl font-bold">
            <span className="text-primary">Rok</span>Tracker
          </Link>
        </div>
        <div className="flex-none">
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

      <div className="drawer lg:drawer-open">
        <input id="drawer" type="checkbox" className="drawer-toggle" />

        {/* Main content */}
        <div className="drawer-content">
          <main className="p-4 lg:p-6">
            {children}
          </main>
        </div>

        {/* Sidebar */}
        <div className="drawer-side">
          <label htmlFor="drawer" className="drawer-overlay"></label>
          <div className="menu p-4 w-64 min-h-full bg-base-100">
            <ul className="space-y-2">
              {navItems.map((item) => {
                const Icon = item.icon;
                const active = isActive(item.path);

                return (
                  <li key={item.path}>
                    <Link
                      to={item.path}
                      className={`flex items-center gap-3 ${
                        active ? 'active' : ''
                      }`}
                    >
                      <Icon className="w-5 h-5" />
                      <span>{item.name}</span>
                    </Link>
                  </li>
                );
              })}
            </ul>

            {/* Footer info */}
            <div className="mt-auto pt-4 border-t border-base-300">
              <div className="text-xs text-base-content/60 px-4">
                <p>RokTracker v1.0</p>
                <p className="mt-1">Real-time Kingdom Analytics</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
