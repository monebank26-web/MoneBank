import React from 'react';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts';
import { useTheme } from '../../../core/context/ThemeContext';

const moneda = (v) =>
  new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(v || 0);
const compacto = (v) =>
  new Intl.NumberFormat('es-CO', { notation: 'compact', maximumFractionDigits: 1 }).format(v || 0);

export const GraficaMovimientos = ({ data }) => {
  const isDark = useTheme().theme === 'dark';

  const c = {
    card: isDark ? '#1e1a16' : '#ffffff',
    border: isDark ? '#2e2820' : '#ece6dc',
    text: isDark ? '#f2ede4' : '#1c1917',
    muted: isDark ? '#a8a29e' : '#78716c',
    ok: isDark ? '#34d399' : '#10b981',
    danger: isDark ? '#f87171' : '#ef4444',
  };

  const card = {
    background: c.card,
    border: `1px solid ${c.border}`,
    borderRadius: 20,
    padding: 24,
    color: c.text,
    boxShadow: '0 10px 30px -15px rgba(245,158,11,.30)',
  };

  if (!data || data.length === 0) {
    return <div style={card}><p>No hay datos de movimientos disponibles.</p></div>;
  }

  if (!data.some((d) => 'tipo_transaccion' in d)) {
    return (
      <div style={card}>
        <h3 style={{ margin: 0 }}>Ingresos vs. Gastos</h3>
        <p style={{ color: c.muted, fontSize: 13 }}>
          Falta el campo <code>tipo_transaccion</code> en la respuesta del backend.
        </p>
      </div>
    );
  }

  const sumar = (tipo) =>
    data.filter((d) => d.tipo_transaccion === tipo).reduce((s, d) => s + Number(d.total), 0);

  const totalIngresos = sumar('INGRESO');
  const totalGastos = sumar('GASTO');
  const total = totalIngresos + totalGastos;
  const balance = totalIngresos - totalGastos;

  if (total === 0) {
    return (
      <div style={card}>
        <h3 style={{ margin: 0 }}>Ingresos vs. Gastos</h3>
        <p style={{ color: c.muted }}>No hay movimientos registrados en este periodo.</p>
      </div>
    );
  }

  const movimientos = [
    { nombre: 'Ingresos', total: totalIngresos, color: '#3b9ad9' },
    { nombre: 'Gastos', total: totalGastos, color: '#f5b73d' },
  ].filter((m) => m.total > 0);

  return (
    <div style={card}>
      <h3 style={{ margin: '0 0 4px', fontSize: 18 }}>Ingresos vs. Gastos</h3>
      <p style={{ margin: '0 0 8px', color: c.muted, fontSize: 13 }}>
        {((totalIngresos / total) * 100).toFixed(1)}% ingresos · {((totalGastos / total) * 100).toFixed(1)}% gastos
      </p>

      <div style={{ position: 'relative' }}>
        <ResponsiveContainer width="100%" height={230}>
          <PieChart>
            <Pie
              data={movimientos}
              dataKey="total"
              nameKey="nombre"
              innerRadius={70}
              outerRadius={98}
              paddingAngle={4}
              cornerRadius={8}
              stroke="none"
              animationDuration={1200}
            >
              {movimientos.map((m, i) => <Cell key={i} fill={m.color} />)}
            </Pie>
            <Tooltip
              formatter={(v) => moneda(v)}
              contentStyle={{ background: c.card, border: `1px solid ${c.border}`, borderRadius: 12, color: c.text }}
              itemStyle={{ color: c.text }}
            />
          </PieChart>
        </ResponsiveContainer>

        <div style={{ position: 'absolute', inset: 0, display: 'grid', placeItems: 'center', pointerEvents: 'none', textAlign: 'center' }}>
          <div>
            <small style={{ color: c.muted }}>Balance</small>
            <div style={{ fontSize: 20, fontWeight: 700, color: balance >= 0 ? c.ok : c.danger }}>
              $ {compacto(balance)}
            </div>
          </div>
        </div>
      </div>

      <ul style={{ listStyle: 'none', margin: '8px 0 0', padding: 0, display: 'grid', gap: 8 }}>
        {movimientos.map((m) => (
          <li key={m.nombre} style={{ display: 'flex', alignItems: 'center', gap: 10, fontSize: 14 }}>
            <i style={{ width: 10, height: 10, borderRadius: 99, background: m.color }} />
            <span style={{ flex: 1 }}>{m.nombre}</span>
            <b title={moneda(m.total)}>$ {compacto(m.total)}</b>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default GraficaMovimientos;