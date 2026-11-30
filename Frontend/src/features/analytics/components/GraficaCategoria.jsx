import React from 'react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell } from 'recharts';
import { useTheme } from '../../../core/context/ThemeContext';

const PALETA = ['#f5b73d', '#3b9ad9', '#4cc38a', '#8b7cf6', '#f2784b', '#e66fa8', '#2fc4c4', '#c9a227'];

const moneda = (v) =>
  new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(v || 0);

const compacto = (v) => {
  const n = Number(v || 0);
  const a = Math.abs(n);
  const f = (x) => x.toLocaleString('es-CO', { maximumFractionDigits: 1 });
  if (a >= 1e12) return `${f(n / 1e12)} B`;
  if (a >= 1e9) return `${f(n / 1e9)} mil M`;
  if (a >= 1e6) return `${f(n / 1e6)} M`;
  if (a >= 1e3) return `${f(n / 1e3)} mil`;
  return f(n);

};
export const GraficaCategoria = ({ data }) => {
  const isDark = useTheme().theme === 'dark';

  const c = {
    card: isDark ? '#1e1a16' : '#ffffff',
    border: isDark ? '#2e2820' : '#ece6dc',
    text: isDark ? '#f2ede4' : '#1c1917',
    muted: isDark ? '#a8a29e' : '#78716c',
  };

  const card = {
    background: c.card,
    border: `1px solid ${c.border}`,
    borderRadius: 20,
    padding: 24,
    color: c.text,
    boxShadow: '0 10px 30px -15px rgba(245,158,11,.30)',
  };

  // Solo gastos (si el backend marca el tipo) y se suman las categorías con el mismo nombre
  const acumulado = {};
  (data || [])
    .filter((d) => !('tipo_transaccion' in d) || String(d.tipo_transaccion).toUpperCase() === 'GASTO')
    .forEach((d) => {
      const nombre = d.nombre ?? d.categoria ?? d.nombre_categoria ?? 'Otros';
      acumulado[nombre] = (acumulado[nombre] || 0) + Number(d.total ?? d.valor ?? d.monto ?? 0);
    });

  const lista = Object.entries(acumulado)
    .map(([nombre, total]) => ({ nombre, total }))
    .filter((d) => d.total > 0)
    .sort((a, b) => b.total - a.total);

  if (!lista.length) {
    return (
      <div style={card}>
        <h3 style={{ margin: 0 }}>Gastos por categoría</h3>
        <p style={{ color: c.muted }}>No hay gastos en este periodo.</p>
      </div>
    );
  }

  const suma = lista.reduce((s, d) => s + d.total, 0);

  return (
    <div style={card}>
      <h3 style={{ margin: '0 0 4px', fontSize: 18 }}>Gastos por categoría</h3>
      <p style={{ margin: '0 0 12px', color: c.muted, fontSize: 13 }}>
        Total gastado: <b style={{ color: c.text }}>{moneda(suma)}</b>
      </p>

      <ResponsiveContainer width="100%" height={lista.length * 46 + 10}>
       <BarChart data={lista} layout="vertical" margin={{ left: 0, right: 130, top: 0, bottom: 0 }}>
          <XAxis type="number" hide />
          <YAxis type="category" dataKey="nombre" width={120} tick={{ fill: c.text, fontSize: 12 }} axisLine={false} tickLine={false} />
          <Tooltip
            cursor={{ fill: 'transparent' }}
            formatter={(v) => [`${moneda(v)} (${((v / suma) * 100).toFixed(1)}%)`, 'Gasto']}
            contentStyle={{ background: c.card, border: `1px solid ${c.border}`, borderRadius: 12, color: c.text }}
            itemStyle={{ color: c.text }}
          />
          <Bar
            dataKey="total"
            radius={[0, 10, 10, 0]}
            barSize={22}
            animationDuration={1000}
            label={({ x, y, width, height, value }) => (
              <text
                x={x + width + 8}
                y={y + height / 2}
                dy={4}
                fill={c.muted}
                fontSize={12}
                style={{ whiteSpace: 'nowrap' }}
              >
                {`$ ${compacto(value)}`}
              </text>
            )}
          >
            {lista.map((_, i) => <Cell key={i} fill={PALETA[i % PALETA.length]} />)}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

export default GraficaCategoria;