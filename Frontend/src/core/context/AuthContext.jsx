
import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { STORAGE_KEYS } from '../constants';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const savedUser = localStorage.getItem(STORAGE_KEYS.USER);
    if (savedUser) {
      setUser(JSON.parse(savedUser));
    }
    setLoading(false);
  }, []);

  const login = (userData) => {
    const { access_token, ...userInfo } = userData;
    const userToSave = { ...userInfo, id: userInfo.id || userInfo.usuario_id || Date.now().toString() };
    localStorage.setItem(STORAGE_KEYS.USER, JSON.stringify(userToSave));
    if (access_token) {
      localStorage.setItem(STORAGE_KEYS.TOKEN, access_token);
    }
    setUser(userToSave);
  };

  const logout = () => {
    if (user?.id) {
      localStorage.removeItem(`${STORAGE_KEYS.CHAT_HISTORIAL}_${user.id}`);
    }
    localStorage.removeItem(STORAGE_KEYS.USER);
    localStorage.removeItem(STORAGE_KEYS.TOKEN);
    setUser(null);
  };

  // Mantiene la sesión sincronizada cuando cambia el tipo efectivo de la
  // cuenta (vinculación/desvinculación) sin perder el token.
  const actualizarUsuario = useCallback((cambios) => {
    setUser((usuarioActual) => {
      if (!usuarioActual) return usuarioActual;

      const actualizado =
        typeof cambios === 'function'
          ? cambios(usuarioActual)
          : { ...usuarioActual, ...cambios };

      localStorage.setItem(
        STORAGE_KEYS.USER,
        JSON.stringify(actualizado)
      );

      return actualizado;
    });
  }, []);

  const isAuthenticated = !!user;

  return (
    <AuthContext.Provider value={{
      user,
      login,
      logout,
      actualizarUsuario,
      isAuthenticated,
      loading,
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth debe usarse dentro de AuthProvider');
  return ctx;
};
