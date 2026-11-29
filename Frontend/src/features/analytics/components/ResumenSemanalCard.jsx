import React from 'react';
import { useTheme } from '../../../core/context/ThemeContext';
import { EstadoSinMovimientos } from './EstadoSinMovimientos';

const formatoMoneda = (valor) =>
  new Intl.NumberFormat('es-CO', {
    style: 'currency',
    currency: 'COP',
    maximumFractionDigits: 0,
  }).format(valor || 0);

const formatoFecha = (fecha) =>
  new Date(fecha).toLocaleDateString('es-CO', { day: '2-digit', month: 'short', year: 'numeric' });

const getTipo = (m) => String(m.tipo_transaccion ?? m.tipo ?? '').toLowerCase();
const esIngreso = (m) => getTipo(m).startsWith('ingreso');
const getMonto = (m) => Number(m.monto ?? m.valor ?? m.total ?? 0);
const getFecha = (m) => m.fecha ?? m.fecha_movimiento ?? m.created_at;
const getTitulo = (m) => m.descripcion ?? m.concepto ?? m.titulo ?? m.categoria ?? 'Movimiento';

export const ResumenSemanalCard = ({ movimientos, data }) => {
  const isDark = useTheme().theme === 'dark';
  const lista = movimientos ?? data?.movimientos ?? [];

  const c = {
    card: isDark ? '#1e1a16' : '#ffffff',
    inner: isDark ? '#14110e' : '#f6f3ee',
    border: isDark ? '#2e2820' : '#ece6dc',
    text: isDark ? '#f2ede4' : '#1c1917',
    muted: isDark ? '#a8a29e' : '#78716c',
    ingreso: '#3b9ad9',
    gasto: '#f5b73d',
    ok: isDark ? '#34d399' : '#10b981',
    danger: isDark ? '#f87171' : '#ef4444',
    brand: '#f59e0b',
  };

  // Totales: de la lista si existe; si no, los que manda el backend
  let totalIngresos = 0;
  let totalGastos = 0;
  if (lista.length) {
    totalIngresos = lista.filter(esIngreso).reduce((s, m) => s + getMonto(m), 0);
    totalGastos = lista.filter((m) => !esIngreso(m)).reduce((s, m) => s + getMonto(m), 0);
  } else if (data) {
    totalIngresos = Number(data.total_ingresos || 0);
    totalGastos = Number(data.total_gastos || 0);
  }
  const balance = totalIngresos - totalGastos;

  const hayDatos = lista.length > 0 || totalIngresos > 0 || totalGastos > 0;
  if (!hayDatos) {
    return <EstadoSinMovimientos mensaje={data?.mensaje || 'Aún no tienes movimientos registrados.'} />;
  }

  const ordenados = [...lista].sort((a, b) => new Date(getFecha(b)) - new Date(getFecha(a)));

  const kpi = (titulo, valor, color) => (
    <div
      className="rs-kpi"
      style={{ background: c.inner, border: `1px solid ${c.border}`, borderRadius: 16, padding: 16 }}
    >
      <span style={{ color: c.muted, fontSize: 11, letterSpacing: '.08em', textTransform: 'uppercase' }}>
        {titulo}
      </span>
      <strong style={{ display: 'block', fontSize: 22, marginTop: 6, color }}>{formatoMoneda(valor)}</strong>
    </div>
  );

  return (
    <div
      style={{
        background: c.card,
        border: `1px solid ${c.border}`,
        borderRadius: 20,
        padding: 24,
        color: c.text,
        boxShadow: '0 10px 30px -15px rgba(245,158,11,.30)',
      }}
    >
      <style>{`
        @keyframes rs-in { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: none; } }
        .rs-kpi { transition: transform .2s; }
        .rs-kpi:hover { transform: translateY(-3px); }
      `}</style>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 12 }}>
        <div>
          <h3 style={{ margin: 0, fontSize: 22 }}>Resumen de movimientos</h3>
          {ordenados.length > 0 && (
            <p style={{ margin: '4px 0 0', color: c.muted, fontSize: 14 }}>
              {formatoFecha(getFecha(ordenados[ordenados.length - 1]))} — {formatoFecha(getFecha(ordenados[0]))}
            </p>
          )}
        </div>
        {ordenados.length > 0 && (
          <span
            style={{
              background: 'rgba(245,158,11,.15)',
              color: c.brand,
              border: '1px solid rgba(245,158,11,.4)',
              padding: '6px 12px',
              borderRadius: 999,
              fontSize: 12,
              fontWeight: 700,
              whiteSpace: 'nowrap',
            }}
          >
            {ordenados.length} movimientos
          </span>
        )}
      </div>

      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(170px, 1fr))',
          gap: 14,
          margin: '20px 0',
        }}
      >
        {kpi('Ingresos', totalIngresos, c.ingreso)}
        {kpi('Gastos', totalGastos, c.gasto)}
        {kpi('Balance', balance, balance >= 0 ? c.ok : c.danger)}
      </div>

      {ordenados.length > 0 && (
        <>
          <h4 style={{ margin: '8px 0 12px', color: c.muted, fontSize: 13, letterSpacing: '.08em', textTransform: 'uppercase' }}>
            Movimientos
          </h4>
          <ul style={{ listStyle: 'none', margin: 0, padding: 0, display: 'grid', gap: 10 }}>
            {ordenados.map((m, i) => {
              const ing = esIngreso(m);
              const color = ing ? c.ok : c.gasto;
              return (
                <li
                  key={m.id ?? i}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: 14,
                    background: c.inner,
                    border: `1px solid ${c.border}`,
                    borderRadius: 14,
                    padding: '12px 14px',
                    opacity: 0,
                    animation: 'rs-in .4s ease forwards',
                    animationDelay: `${i * 60}ms`,
                  }}
                >
                  <div
                    style={{
                      width: 38,
                      height: 38,
                      borderRadius: 12,
                      display: 'grid',
                      placeItems: 'center',
                      fontWeight: 700,
                      color,
                      background: ing ? 'rgba(16,185,129,.15)' : 'rgba(245,183,61,.15)',
                    }}
                  >
                    {ing ? '↙' : '↗'}
                  </div>
                  <div style={{ flex: 1, minWidth: 0, display: 'grid' }}>
                    <b style={{ whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{getTitulo(m)}</b>
                    <small style={{ color: c.muted }}>
                      {m.categoria ? `${m.categoria} · ` : ''}
                      {formatoFecha(getFecha(m))}
                    </small>
                  </div>
                  <strong style={{ color }}>
                    {ing ? '+' : '-'}
                    {formatoMoneda(getMonto(m))}
                  </strong>
                </li>
              );
            })}
          </ul>
        </>
      )}
    </div>
  );
};