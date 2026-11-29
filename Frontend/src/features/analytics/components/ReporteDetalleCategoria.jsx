import React, { useState } from 'react';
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

export const ReporteDetalleCategoria = ({ detalle }) => {
  const isDark = useTheme().theme === 'dark';
  const [busqueda, setBusqueda] = useState('');
  const [tipo, setTipo] = useState('TODOS');

  const c = {
    card: isDark ? '#1e1a16' : '#ffffff',
    inner: isDark ? '#14110e' : '#f6f3ee',
    border: isDark ? '#2e2820' : '#ece6dc',
    text: isDark ? '#f2ede4' : '#1c1917',
    muted: isDark ? '#a8a29e' : '#78716c',
    ingreso: '#3b9ad9',
    gasto: '#f5b73d',
    brand: '#f59e0b',
  };

  const card = {
    background: c.card,
    border: `1px solid ${c.border}`,
    borderRadius: 20,
    padding: 24,
    margin: '16px 0',
    color: c.text,
    boxShadow: '0 10px 30px -15px rgba(245,158,11,.30)',
  };

  if (!detalle || detalle.length === 0) {
    return (
      <div style={{ ...card, textAlign: 'center' }}>
        <div style={{ fontSize: 36 }}>📊</div>
        <p style={{ color: c.muted }}>No hay movimientos registrados en este periodo.</p>
      </div>
    );
  }

  const totalPorTipo = detalle.reduce((acc, d) => {
    acc[d.tipo_transaccion] = (acc[d.tipo_transaccion] || 0) + Number(d.total);
    return acc;
  }, {});

  const filas = detalle
    .filter((d) => (tipo === 'TODOS' ? true : d.tipo_transaccion === tipo))
    .filter((d) => String(d.nombre_categoria || '').toLowerCase().includes(busqueda.toLowerCase()))
    .sort((a, b) => Number(b.total) - Number(a.total));

  const chip = (valor, texto) => (
    <button
      onClick={() => setTipo(valor)}
      style={{
        padding: '6px 14px',
        borderRadius: 999,
        cursor: 'pointer',
        fontWeight: 600,
        fontSize: 13,
        border: `1px solid ${tipo === valor ? c.brand : c.border}`,
        background: tipo === valor ? 'rgba(245,158,11,.15)' : 'transparent',
        color: tipo === valor ? c.brand : c.muted,
      }}
    >
      {texto}
    </button>
  );

  return (
    <div style={card}>
      <style>{`@keyframes dc-in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}`}</style>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
        <div>
          <h3 style={{ margin: 0, fontSize: 18 }}>Detalle por categoría</h3>
          <p style={{ margin: '4px 0 0', color: c.muted, fontSize: 13 }}>
            Mostrando {filas.length} de {detalle.length} categorías
          </p>
        </div>
        <input
          type="search"
          placeholder="Buscar categoría…"
          value={busqueda}
          onChange={(e) => setBusqueda(e.target.value)}
          aria-label="Buscar categoría"
          style={{ padding: '8px 14px', borderRadius: 12, border: `1px solid ${c.border}`, background: c.inner, color: c.text, outline: 'none' }}
        />
      </div>

      <div style={{ display: 'flex', gap: 8, margin: '16px 0' }}>
        {chip('TODOS', 'Todos')}
        {chip('INGRESO', 'Ingresos')}
        {chip('GASTO', 'Gastos')}
      </div>

      <div style={{ display: 'grid', gap: 10 }}>
        {filas.map((d, i) => {
          const esIng = d.tipo_transaccion === 'INGRESO';
          const color = esIng ? c.ingreso : c.gasto;
          const pct = totalPorTipo[d.tipo_transaccion] > 0 ? (Number(d.total) / totalPorTipo[d.tipo_transaccion]) * 100 : 0;
          return (
            <div
              key={i}
              style={{
                background: c.inner,
                border: `1px solid ${c.border}`,
                borderRadius: 14,
                padding: '12px 16px',
                opacity: 0,
                animation: 'dc-in .4s ease forwards',
                animationDelay: `${i * 50}ms`,
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 10, minWidth: 0 }}>
                  <span style={{ width: 10, height: 10, borderRadius: 99, background: color, flexShrink: 0 }} />
                  <b style={{ whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{d.nombre_categoria}</b>
                  <span style={{ fontSize: 11, padding: '2px 8px', borderRadius: 999, color, background: `${color}22`, fontWeight: 700 }}>
                    {esIng ? 'Ingreso' : 'Gasto'}
                  </span>
                </div>
                <b title={moneda(d.total)} style={{ color, whiteSpace: 'nowrap' }}>{compacto(d.total)}</b>
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginTop: 10 }}>
                <div style={{ flex: 1, height: 8, borderRadius: 99, background: c.border, overflow: 'hidden' }}>
                  <div style={{ width: `${pct}%`, height: '100%', background: color, borderRadius: 99, transition: 'width .8s ease' }} />
                </div>
                <small style={{ color: c.muted, width: 48, textAlign: 'right' }}>{pct.toFixed(1)}%</small>
              </div>
            </div>
          );
        })}

        {filas.length === 0 && (
          <p style={{ color: c.muted, textAlign: 'center', margin: '8px 0 0' }}>
            No hay categorías que coincidan con “{busqueda}”.
          </p>
        )}
      </div>
    </div>
  );
};

export default ReporteDetalleCategoria;