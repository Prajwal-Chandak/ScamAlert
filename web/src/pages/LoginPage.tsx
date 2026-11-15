import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ShieldAlert, Lock, Mail, ArrowRight } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const LoginPage: React.FC = () => {
  const navigate = useNavigate();
  const { login, setDemoUser, isLoading } = useAuth();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await login({ email, password });
      navigate('/dashboard');
    } catch {
      // Handled in ToastContext
    }
  };

  const handleQuickDemo = (role: 'user' | 'moderator' | 'admin') => {
    setDemoUser(role);
    navigate(role === 'admin' ? '/admin' : role === 'moderator' ? '/moderator' : '/dashboard');
  };

  return (
    <div className="min-h-[80vh] flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md p-8 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-2xl space-y-6">
        {/* Brand Header */}
        <div className="text-center space-y-2">
          <div className="w-12 h-12 rounded-xl bg-gradient-to-tr from-sky-500 to-indigo-600 p-0.5 shadow-glow-blue mx-auto flex items-center justify-center">
            <div className="w-full h-full bg-slate-950 rounded-[10px] flex items-center justify-center">
              <ShieldAlert className="w-6 h-6 text-sky-400" />
            </div>
          </div>
          <h2 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
            Secure Sign In
          </h2>
          <p className="text-xs text-slate-500">
            Access your ScamAlert threat intelligence and reporting account.
          </p>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">
              Email Address
            </label>
            <div className="relative">
              <Mail className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="citizen@example.com"
                className="w-full pl-9 pr-3 py-2.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-white text-xs focus:outline-none focus:border-sky-500"
              />
            </div>
          </div>

          <div>
            <label className="text-xs font-semibold text-slate-700 dark:text-slate-300 block mb-1">
              Password
            </label>
            <div className="relative">
              <Lock className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••••••"
                className="w-full pl-9 pr-3 py-2.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-white text-xs focus:outline-none focus:border-sky-500"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full py-2.5 rounded-xl bg-sky-600 hover:bg-sky-500 text-white font-semibold text-xs tracking-wide shadow-glow-blue flex items-center justify-center space-x-1.5 transition-colors disabled:opacity-50"
          >
            <span>{isLoading ? 'Verifying Credentials...' : 'Authenticate'}</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </form>

        {/* Quick Demo Access Bar */}
        <div className="pt-2 border-t border-slate-200 dark:border-slate-800 space-y-2">
          <span className="text-[10px] font-mono font-bold uppercase text-slate-400 text-center block">
            Instant Demo Profiles
          </span>
          <div className="grid grid-cols-3 gap-2">
            <button
              onClick={() => handleQuickDemo('user')}
              className="py-1.5 px-2 rounded-lg border border-slate-200 dark:border-slate-800 text-[11px] font-semibold text-sky-400 hover:bg-sky-500/10"
            >
              Citizen
            </button>
            <button
              onClick={() => handleQuickDemo('moderator')}
              className="py-1.5 px-2 rounded-lg border border-slate-200 dark:border-slate-800 text-[11px] font-semibold text-amber-400 hover:bg-amber-500/10"
            >
              Analyst
            </button>
            <button
              onClick={() => handleQuickDemo('admin')}
              className="py-1.5 px-2 rounded-lg border border-slate-200 dark:border-slate-800 text-[11px] font-semibold text-rose-400 hover:bg-rose-500/10"
            >
              Admin
            </button>
          </div>
        </div>

        {/* Footer */}
        <p className="text-center text-xs text-slate-500">
          Don't have an account yet?{' '}
          <Link to="/register" className="text-sky-500 hover:underline font-semibold">
            Join the Defense Network
          </Link>
        </p>
      </div>
    </div>
  );
};
