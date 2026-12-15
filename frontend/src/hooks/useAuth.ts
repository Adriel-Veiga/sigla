import { useCallback, useEffect, useState } from "react";

import { fetchMe, fetchSetupStatus, login, logout, register } from "../api/client";
import type { User } from "../api/types";

type AuthStatus = "loading" | "ready";

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [needsSetup, setNeedsSetup] = useState(false);
  const [status, setStatus] = useState<AuthStatus>("loading");

  useEffect(() => {
    let active = true;

    const load = async () => {
      let setupPending = false;
      try {
        setupPending = (await fetchSetupStatus()).needsSetup;
      } catch {
        setupPending = false;
      }

      if (!active) {
        return;
      }
      setNeedsSetup(setupPending);

      if (setupPending) {
        setUser(null);
        return;
      }

      try {
        const me = await fetchMe();
        if (active) {
          setUser(me);
        }
      } catch {
        if (active) {
          setUser(null);
        }
      }
    };

    void load().finally(() => {
      if (active) {
        setStatus("ready");
      }
    });

    const handleUnauthorized = () => setUser(null);
    window.addEventListener("sigla:unauthorized", handleUnauthorized);

    return () => {
      active = false;
      window.removeEventListener("sigla:unauthorized", handleUnauthorized);
    };
  }, []);

  const signIn = useCallback(async (email: string, password: string) => {
    const me = await login(email, password);
    setUser(me);
    return me;
  }, []);

  const signUp = useCallback(async (name: string, email: string, password: string) => {
    const me = await register({ name, email, password });
    setUser(me);
    setNeedsSetup(false);
    return me;
  }, []);

  const signOut = useCallback(async () => {
    try {
      await logout();
    } finally {
      setUser(null);
    }
  }, []);

  return { user, needsSetup, status, signIn, signUp, signOut };
}
