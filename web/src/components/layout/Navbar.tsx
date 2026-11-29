import React, { useState, useEffect, useCallback } from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  ShieldAlert,
  Search,
  PlusCircle,
  Network,
  Radio,
  Sun,
  Moon,
  Bell,
  BellRing,
  User as UserIcon,
  LogOut,
  ShieldCheck,
  Cpu,
  ChevronDown,
} from 'lucide-react';
import { useTheme } from '../../context/ThemeContext';
import { useAuth } from '../../context/AuthContext';
import { BrandLogo } from '../common/BrandLogo';
import { alertService } from '../../services/api';
import { Alert } from '../../types';

export const Navbar: React.FC = () => {
  const { theme, toggleTheme } = useTheme();
  const { user, isAuthenticated, logout, isModerator, isAdmin, setDemoUser } = useAuth();
  const location = useLocation();
  const [isProfileOpen, setIsProfileOpen] = useState(false);
  const [isAlertsOpen, setIsAlertsOpen] = useState(false);
  const [liveAlerts, setLiveAlerts] = useState<Alert[]>([]);

  const loadNavbarAlerts = useCallback(async () => {
    try {
      const res = await alertService.getAlerts({ size: 4 });
      setLiveAlerts(res.items || []);
    } catch {
      setLiveAlerts([]);
    }
  }, []);

  useEffect(() => {
    loadNavbarAlerts();
    let es: EventSource | null = null;
    try {
      es = new EventSource(alertService.getStreamUrl());
      es.addEventListener('alert_published', () => loadNavbarAlerts());
      es.addEventListener('alert_withdrawn', () => loadNavbarAlerts());
    } catch {
      // fallback silently
    }
    return () => {
      if (es) es.close();
    };
  }, [loadNavbarAlerts]);

  const isActive = (path: string) => location.pathname === path;

  return (
    <header className="sticky top-0 z-40 w-full border-b border-slate-200 dark:border-slate-800/80 bg-white/85 dark:bg-[#0B1220]/90 backdrop-blur-md transition-colors">
      {/* Top Threat Telemetry Micro-Bar */}
      <div className="bg-slate-100 dark:bg-slate-900/95 px-4 py-1 border-b border-slate-200 dark:border-slate-800/50 flex items-center justify-between text-[11px] font-mono text-slate-600 dark:text-slate-400">
        <div className="flex items-center space-x-3 overflow-hidden">
          <span className="flex items-center text-teal-600 dark:text-[#14B8A6] font-bold shrink-0">
            <span className="w-2 h-2 rounded-full bg-[#14B8A6] animate-pulse mr-1.5"></span>
            DEFENSE NODE ACTIVE
          </span>
          <span className="hidden md:inline text-slate-400">|</span>
          <span className="truncate text-slate-500 dark:text-slate-400">
            {liveAlerts.length > 0
              ? `LIVE ADVISORY: ${liveAlerts[0].title}`
              : 'One report. Shared intelligence. A safer digital community.'}
          </span>
        </div>
        <div className="flex items-center space-x-3 shrink-0 pl-2">
          <span className="font-semibold text-rose-500 dark:text-rose-400">
            HELPLINE: 1930
          </span>
          <span className="hidden sm:inline text-slate-400">|</span>
          <span className="hidden sm:inline text-slate-500">I4C / cybercrime.gov.in</span>
        </div>
      </div>

      {/* Main Navigation Bar */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        {/* Brand Logo */}
        <Link to="/" className="flex items-center group">
          <BrandLogo size="md" subtitle="Fraud Intelligence" />
        </Link>

        {/* Primary Navigation Links */}
        <nav className="hidden lg:flex items-center space-x-1">
          <Link
            to="/checker"
            className={`px-3 py-2 rounded-lg text-xs font-semibold tracking-wide transition-colors flex items-center space-x-1.5 ${
              isActive('/checker')
                ? 'bg-sky-500/10 text-sky-500 dark:text-sky-400'
                : 'text-slate-600 dark:text-slate-300 hover:text-sky-500 dark:hover:text-white'
            }`}
          >
            <Search className="w-4 h-4" />
            <span>Scam Checker</span>
          </Link>

          <Link
            to="/report"
            className={`px-3 py-2 rounded-lg text-xs font-semibold tracking-wide transition-colors flex items-center space-x-1.5 ${
              isActive('/report')
                ? 'bg-sky-500/10 text-sky-500 dark:text-sky-400'
                : 'text-slate-600 dark:text-slate-300 hover:text-sky-500 dark:hover:text-white'
            }`}
          >
            <PlusCircle className="w-4 h-4" />
            <span>Report Incident</span>
          </Link>

          <Link
            to="/threats"
            className={`px-3 py-2 rounded-lg text-xs font-semibold tracking-wide transition-colors flex items-center space-x-1.5 ${
              isActive('/threats')
                ? 'bg-sky-500/10 text-sky-500 dark:text-sky-400'
                : 'text-slate-600 dark:text-slate-300 hover:text-sky-500 dark:hover:text-white'
            }`}
          >
            <Radio className="w-4 h-4" />
            <span>Threat Feed</span>
          </Link>

          <Link
            to="/campaigns"
            className={`px-3 py-2 rounded-lg text-xs font-semibold tracking-wide transition-colors flex items-center space-x-1.5 ${
              isActive('/campaigns')
                ? 'bg-sky-500/10 text-sky-500 dark:text-sky-400'
                : 'text-slate-600 dark:text-slate-300 hover:text-sky-500 dark:hover:text-white'
            }`}
          >
            <Network className="w-4 h-4" />
            <span>Campaign Graph</span>
          </Link>

          <Link
            to="/alerts"
            className={`px-3 py-2 rounded-lg text-xs font-semibold tracking-wide transition-colors flex items-center space-x-1.5 ${
              isActive('/alerts')
                ? 'bg-teal-500/10 text-teal-600 dark:text-[#14B8A6]'
                : 'text-slate-600 dark:text-slate-300 hover:text-teal-500 dark:hover:text-white'
            }`}
          >
            <BellRing className="w-4 h-4" />
            <span>Alerts</span>
          </Link>

          {isAuthenticated && (
            <Link
              to="/dashboard"
              className={`px-3 py-2 rounded-lg text-xs font-semibold tracking-wide transition-colors flex items-center space-x-1.5 ${
                isActive('/dashboard')
                  ? 'bg-sky-500/10 text-sky-500 dark:text-sky-400'
                  : 'text-slate-600 dark:text-slate-300 hover:text-sky-500 dark:hover:text-white'
              }`}
            >
              <Cpu className="w-4 h-4" />
              <span>My Intel</span>
            </Link>
          )}

          {isModerator && (
            <Link
              to="/moderator"
              className={`px-3 py-2 rounded-lg text-xs font-semibold tracking-wide transition-colors flex items-center space-x-1.5 ${
                isActive('/moderator')
                  ? 'bg-amber-500/10 text-amber-500 dark:text-amber-400'
                  : 'text-slate-600 dark:text-slate-300 hover:text-amber-400'
              }`}
            >
              <ShieldCheck className="w-4 h-4 text-amber-400" />
              <span>Moderation</span>
            </Link>
          )}

          {isAdmin && (
            <Link
              to="/admin"
              className={`px-3 py-2 rounded-lg text-xs font-semibold tracking-wide transition-colors flex items-center space-x-1.5 ${
                isActive('/admin')
                  ? 'bg-rose-500/10 text-rose-500 dark:text-rose-400'
                  : 'text-slate-600 dark:text-slate-300 hover:text-rose-400'
              }`}
            >
              <ShieldAlert className="w-4 h-4 text-rose-400" />
              <span>Admin Center</span>
            </Link>
          )}
        </nav>

        {/* Right Tools & Profile */}
        <div className="flex items-center space-x-2.5">
          {/* Quick Role Switcher (For Evaluation & Demo) */}
          <div className="hidden sm:flex items-center bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg p-0.5 text-[11px] font-mono">
            <button
              onClick={() => setDemoUser('user')}
              className={`px-2 py-1 rounded ${user?.role === 'user' ? 'bg-sky-600 text-white' : 'text-slate-500 hover:text-slate-200'}`}
              title="Test as Normal Reporter"
            >
              User
            </button>
            <button
              onClick={() => setDemoUser('moderator')}
              className={`px-2 py-1 rounded ${user?.role === 'moderator' ? 'bg-amber-600 text-white' : 'text-slate-500 hover:text-slate-200'}`}
              title="Test as Threat Analyst"
            >
              Mod
            </button>
            <button
              onClick={() => setDemoUser('admin')}
              className={`px-2 py-1 rounded ${user?.role === 'admin' ? 'bg-rose-600 text-white' : 'text-slate-500 hover:text-slate-200'}`}
              title="Test as Cyber Admin"
            >
              Admin
            </button>
          </div>

          {/* Theme Toggle */}
          <button
            onClick={toggleTheme}
            className="p-2 rounded-lg border border-slate-200 dark:border-slate-800 text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-900 transition-colors"
            title="Toggle Light/Dark Theme"
          >
            {theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          </button>

          {/* Alerts Bell */}
          <div className="relative">
            <button
              onClick={() => setIsAlertsOpen(!isAlertsOpen)}
              className="relative p-2 rounded-lg border border-slate-200 dark:border-slate-800 text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-900 transition-colors"
            >
              <Bell className="w-4 h-4" />
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-rose-500"></span>
            </button>

            {isAlertsOpen && (
              <div className="absolute right-0 mt-2 w-80 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-xl p-3 z-50">
                <div className="flex items-center justify-between pb-2 border-b border-slate-200 dark:border-slate-800">
                  <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
                    Verified Advisories ({liveAlerts.length})
                  </span>
                  <Link
                    to="/alerts"
                    onClick={() => setIsAlertsOpen(false)}
                    className="text-[11px] text-[#14B8A6] font-semibold hover:underline"
                  >
                    Alert Center
                  </Link>
                </div>
                <div className="mt-2 space-y-2 text-xs">
                  {liveAlerts.length === 0 ? (
                    <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-950 text-slate-500 text-center text-[11px]">
                      No active published bulletins right now.
                    </div>
                  ) : (
                    liveAlerts.map((a) => (
                      <Link
                        key={a.id}
                        to="/alerts"
                        onClick={() => setIsAlertsOpen(false)}
                        className="block p-2 rounded-lg bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 hover:border-[#14B8A6]/40 transition-colors"
                      >
                        <p className="font-semibold text-slate-900 dark:text-white line-clamp-1">{a.title}</p>
                        <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5 line-clamp-1">
                          {a.target_region} • {(a.severity || a.alert_level).replace(/_/g, ' ')}
                        </p>
                      </Link>
                    ))
                  )}
                </div>
              </div>
            )}
          </div>

          {/* User Profile or Login */}
          {isAuthenticated ? (
            <div className="relative">
              <button
                onClick={() => setIsProfileOpen(!isProfileOpen)}
                className="flex items-center space-x-2 pl-2 pr-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-800 hover:bg-slate-100 dark:hover:bg-slate-900 transition-colors"
              >
                <div className="w-7 h-7 rounded-full bg-gradient-to-tr from-sky-500 to-indigo-600 flex items-center justify-center text-xs font-bold text-white uppercase">
                  {user?.full_name?.charAt(0) || 'U'}
                </div>
                <span className="text-xs font-medium text-slate-700 dark:text-slate-200 max-w-[90px] truncate hidden md:inline">
                  {user?.full_name}
                </span>
                <ChevronDown className="w-3 h-3 text-slate-400" />
              </button>

              {isProfileOpen && (
                <div className="absolute right-0 mt-2 w-52 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-xl py-2 z-50">
                  <div className="px-4 py-2 border-b border-slate-200 dark:border-slate-800">
                    <p className="text-xs font-bold text-slate-900 dark:text-white truncate">
                      {user?.full_name}
                    </p>
                    <p className="text-[11px] text-slate-500 dark:text-slate-400 truncate font-mono">
                      {user?.email}
                    </p>
                    <span className="mt-1 inline-block text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-sky-500/10 text-sky-400 border border-sky-500/20">
                      {user?.role}
                    </span>
                  </div>
                  <Link
                    to="/dashboard"
                    onClick={() => setIsProfileOpen(false)}
                    className="flex items-center px-4 py-2 text-xs text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800"
                  >
                    <UserIcon className="w-4 h-4 mr-2" />
                    Security Profile
                  </Link>
                  <button
                    onClick={() => {
                      setIsProfileOpen(false);
                      logout();
                    }}
                    className="w-full flex items-center px-4 py-2 text-xs text-rose-500 hover:bg-rose-500/10"
                  >
                    <LogOut className="w-4 h-4 mr-2" />
                    Secure Sign Out
                  </button>
                </div>
              )}
            </div>
          ) : (
            <div className="flex items-center space-x-2">
              <Link
                to="/login"
                className="px-3 py-1.5 rounded-lg text-xs font-semibold text-slate-700 dark:text-slate-200 hover:text-sky-500 transition-colors"
              >
                Sign In
              </Link>
              <Link
                to="/register"
                className="px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-sky-600 hover:bg-sky-500 text-white shadow-glow-blue transition-colors"
              >
                Join Defense
              </Link>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
