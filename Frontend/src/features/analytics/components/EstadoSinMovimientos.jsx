import React from 'react';
import { useTheme } from '../../../core/context/ThemeContext';

export const EstadoSinMovimientos = ({ mensaje }) => {
  const isDark = useTheme().theme === 'dark';

  return (
    <div
      style={{
        textAlign: 'center',
        padding: 48,
        borderRadius: 20,
        background: isDark ? '#1e1a16' : '#ffffff',
        border: `1px solid ${isDark ? '#2e2820' : '#ece6dc'}`,
        color: isDark ? '#f2ede4' : '#1c1917',
      }}
    >
      <div style={{ fontSize: 40 }}>📊</div>
      <h3 style={{ margin: '12px 0 6px' }}>Tu semana está en blanco</h3>
      <p style={{ margin: 0, color: isDark ? '#a8a29e' : '#78716c' }}>
        {mensaje || 'Registra un ingreso o un gasto y aquí verás tu resumen.'}
      </p>
    </div>
  );
};