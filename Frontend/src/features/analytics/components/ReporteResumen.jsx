import React from 'react';
import { useTheme } from '../../../core/context/ThemeContext';

const moneda = (v) =>
  new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(v || 0);

const compacto = (v) => {
  const n = Number(v || 0);
  const a = Math.abs(n);
  const f = (x) => x.toLocaleString('es-CO', { maximumFractionDigits: 1 });
  if (a >= 1e12) return `$ ${f(n / 1e12)} B`;
  if (a >= 1e9) return `$ ${f(n / 1e9)} mil M`;
  if (a >= 1e6) return `$ ${f(n / 1e6)} M`;
  if (a >= 1e3) return `$ ${f(n / 1e3)} mil`;
  return `$ ${f(n)}`;
};

const fecha = (f) =>
  new Date(f).toLocaleDateString('es-CO', { day: '2-digit', month: 'short', year: 'numeric', timeZone: 'UTC' });

export const ReporteResumen = ({ data }) => {
  const isDark = useTheme().theme === 'dark';
  if (!data) return null;

  const c = {
    card: isDark ? '#1e1a16' : '#ffffff',
    border: isDark ? '#2e2820' : '#ece6dc',
    text: isDark ? '#f2ede4' : '#1c1917',
    muted: isDark ? '#a8a29e' : '#78716c',
    track: isDark ? '#2e2820' : '#ece6dc',
    ingreso: '#3b9ad9',
    gasto: '#f5b73d',
    ok: isDark ? '#34d399' : '#10b981',
    danger: isDark ? '#f87171' : '#ef4444',
  };

  const ingresos = Number(data.total_ingresos) || 0;
  const gastos = Number(data.total_gastos) || 0;
  const balance = Number(data.balance) || 0;
  const pctFlujo = ingresos > 0 ? Math.min(100, (gastos / ingresos) * 100) : 0;
  const pctAhorro = ingresos > 0 ? (balance / ingresos) * 100 : 0;
  const positivo = balance >= 0;

  const card = {
    background: c.card,
    border: `1px solid ${c.border}`,
    borderRadius: 20,
    padding: 20,
    color: c.text,
    minWidth: 0,
    boxShadow: '0 10px 30px -15px rgba(245,158,11,.30)',
  };

  const etiqueta = {
    margin: 0,
    color: c.muted,
    fontSize: 11,
    letterSpacing: '.08em',
    textTransform: 'uppercase',
    fontWeight: 600,
  };

  const grande = (color) => ({
    margin: '8px 0',
    fontSize: 28,
    fontWeight: 800,
    color,
    whiteSpace: 'nowrap',
    overflow: 'hidden',
    textOverflow: 'ellipsis',
  });

  return (
    <>
      <style>{`
        .rr-card { transition: transform .2s; }
        .rr-card:hover { transform: translateY(-3px); }
        @keyframes rr-bar { from { width: 0; } }
      `}</style>

      <p style={{ color: c.muted, margin: '8px 0 16px' }}>
        Periodo: {fecha(data.periodo_inicio)} – {fecha(data.periodo_fin)}
      </p>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: 16 }}>
        {/* Ingresos */}
        <article className="rr-card" title={moneda(ingresos)} style={card}>
          <h3 style={etiqueta}>↙ Ingresos del periodo</h3>
          <p style={grande(c.ingreso)}>{compacto(ingresos)}</p>
          <small style={{ color: c.muted }}>Total recibido</small>
        </article>

        {/* Gastos */}
        <article className="rr-card" title={moneda(gastos)} style={card}>
          <h3 style={etiqueta}>↗ Gastos totales</h3>
          <p style={grande(c.gasto)}>{compacto(gastos)}</p>
          <div style={{ height: 8, borderRadius: 99, background: c.track, overflow: 'hidden' }}>
            <div
              style={{
                width: `${pctFlujo}%`,
                height: '100%',
                background: pctFlujo >= 100 ? c.danger : c.gasto,
                borderRadius: 99,
                animation: 'rr-bar 1s ease',
              }}
            />
          </div>
          <small style={{ color: c.muted, display: 'block', marginTop: 6 }}>
            {pctFlujo.toFixed(1)}% de tus ingresos
          </small>
        </article>

        {/* Balance */}
        <article className="rr-card" title={moneda(balance)} style={card}>
          <h3 style={etiqueta}>＝ Balance neto</h3>
          <p style={grande(positivo ? c.ok : c.danger)}>{compacto(balance)}</p>
          <span
            style={{
              display: 'inline-block',
              padding: '4px 12px',
              borderRadius: 999,
              fontSize: 12,
              fontWeight: 700,
              color: positivo ? c.ok : c.danger,
              background: positivo ? 'rgba(16,185,129,.15)' : 'rgba(239,68,68,.15)',
            }}
          >
            Capacidad de ahorro: {pctAhorro.toFixed(1)}%
          </span>
        </article>
      </div>
    </>
  );
};

export default ReporteResumen;