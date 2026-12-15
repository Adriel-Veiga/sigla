import { useCallback, useEffect, useState } from "react";

import { fetchMe, login, logout } from "../api/client";
import type { User } from "../api/types";

type AuthStatus = "loading" | "ready";

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [status, setStatus] = useState<AuthStatus>("loading");

  useEffect(() => {
    let active = true;

    fetchMe()
      .then((me) => {
        if (active) {
          setUser(me);
        }
      })
      .catch(() => {
        if (active) {
          setUser(null);
        }
      })
      .finally(() => {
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

  const signOut = useCallback(async () => {
    try {
      await logout();
    } finally {
      setUser(null);
    }
  }, []);

  return { user, status, signIn, signOut };
}
