import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { useEffect, useState } from 'react';
import Layout from './components/Layout/Layout';
import Dashboard from './pages/Dashboard';
import Governors from './pages/Governors';
import GovernorProfile from './pages/GovernorProfile';
import Alliances from './pages/Alliances';
import Trends from './pages/Trends';
import Scans from './pages/Scans';
import ScanComparison from './pages/ScanComparison';
import { wsService } from './services/api';
import { useQueryClient } from '@tanstack/react-query';

function App() {
  const [theme, setTheme] = useState<'light' | 'dark'>('dark');
  const queryClient = useQueryClient();

  useEffect(() => {
    // Set initial theme
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  useEffect(() => {
    // Connect to WebSocket for real-time updates
    wsService.connect();

    // Listen for new scan events
    wsService.on('new_scan', (data) => {
      console.log('New scan detected:', data);
      // Invalidate all queries to refetch data
      queryClient.invalidateQueries();
    });

    return () => {
      wsService.disconnect();
    };
  }, [queryClient]);

  const toggleTheme = () => {
    const newTheme = theme === 'light' ? 'dark' : 'light';
    setTheme(newTheme);
    document.documentElement.setAttribute('data-theme', newTheme);
  };

  return (
    <Router>
      <Layout theme={theme} toggleTheme={toggleTheme}>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/governors" element={<Governors />} />
          <Route path="/governors/:id" element={<GovernorProfile />} />
          <Route path="/alliances" element={<Alliances />} />
          <Route path="/trends" element={<Trends />} />
          <Route path="/scans" element={<Scans />} />
          <Route path="/compare" element={<ScanComparison />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;
