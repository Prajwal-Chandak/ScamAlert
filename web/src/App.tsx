import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider } from './context/ThemeContext';
import { ToastProvider } from './context/ToastContext';
import { AuthProvider } from './context/AuthContext';
import { Navbar } from './components/layout/Navbar';
import { Footer } from './components/layout/Footer';
import { LandingPage } from './pages/LandingPage';
import { CheckerPage } from './pages/CheckerPage';
import { ReportPage } from './pages/ReportPage';
import { ThreatExplorerPage } from './pages/ThreatExplorerPage';
import { CampaignExplorerPage } from './pages/CampaignExplorerPage';
import { AlertsPage } from './pages/AlertsPage';
import { UserDashboardPage } from './pages/UserDashboardPage';
import { ModeratorDashboardPage } from './pages/ModeratorDashboardPage';
import { AdminDashboardPage } from './pages/AdminDashboardPage';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';

export const App: React.FC = () => {
  return (
    <ThemeProvider>
      <ToastProvider>
        <AuthProvider>
          <BrowserRouter>
            <div className="min-h-screen flex flex-col bg-slate-50 dark:bg-[#070b14] text-slate-900 dark:text-slate-100 transition-colors">
              <Navbar />
              <main className="flex-1">
                <Routes>
                  <Route path="/" element={<LandingPage />} />
                  <Route path="/checker" element={<CheckerPage />} />
                  <Route path="/report" element={<ReportPage />} />
                  <Route path="/threats" element={<ThreatExplorerPage />} />
                  <Route path="/campaigns" element={<CampaignExplorerPage />} />
                  <Route path="/alerts" element={<AlertsPage />} />
                  <Route path="/dashboard" element={<UserDashboardPage />} />
                  <Route path="/moderator" element={<ModeratorDashboardPage />} />
                  <Route path="/admin" element={<AdminDashboardPage />} />
                  <Route path="/login" element={<LoginPage />} />
                  <Route path="/register" element={<RegisterPage />} />
                  <Route path="*" element={<Navigate to="/" replace />} />
                </Routes>
              </main>
              <Footer />
            </div>
          </BrowserRouter>
        </AuthProvider>
      </ToastProvider>
    </ThemeProvider>
  );
};

export default App;
