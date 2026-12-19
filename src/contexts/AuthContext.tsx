import { createContext, useContext, useState, useEffect, useCallback, type ReactNode } from 'react';
import type { User } from '@supabase/supabase-js';
import supabase from '../lib/supabase';
import { api } from '../lib/api';

interface MeInfo { registered: boolean; email: string | null; role: string | null }
interface AuthValue {
  user: User | null;
  role: string | null;
  registered: boolean;
  loading: boolean;
  refreshMe: () => Promise<void>;
  signOut: () => Promise<void>;
}

const AuthContext = createContext<AuthValue>({ user: null, role: null, registered: false, loading: true, refreshMe: async () => {}, signOut: async () => {} });

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [role, setRole] = useState<string | null>(null);
  const [registered, setRegistered] = useState(false);
  const [loading, setLoading] = useState(true);

  const refreshMe = useCallback(async () => {
    const { data } = await supabase.auth.getSession();
    if (!data.session) { setRole(null); setRegistered(false); return; }
    try {
      const me = await api<MeInfo>('/api/users?me=1');
      setRole(me.role);
      setRegistered(me.registered);
    } catch { setRole(null); setRegistered(false); }
  }, []);

  useEffect(() => {
    supabase.auth.getSession().then(async ({ data }) => {
      setUser(data.session?.user ?? null);
      await refreshMe();
      setLoading(false);
    });
    const { data: { subscription } } = supabase.auth.onAuthStateChange(async (_event, session) => {
      setUser(session?.user ?? null);
      await refreshMe();
      setLoading(false);
    });
    return () => subscription.unsubscribe();
  }, [refreshMe]);

  const signOut = useCallback(async () => {
    await supabase.auth.signOut();
    setUser(null); setRole(null); setRegistered(false);
  }, []);

  return <AuthContext.Provider value={{ user, role, registered, loading, refreshMe, signOut }}>{children}</AuthContext.Provider>;
}

export const useAuth = () => useContext(AuthContext);
