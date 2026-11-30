import React from 'react';
import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts';
import { useTheme } from '../../../core/context/ThemeContext';

const MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];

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

const num = (v) => Number(v || 0);

const etiqueta = (f) => {
  const m = String(f ?? '').match(/^(\d{4})-(\d{2})-(\d{2})/);
  return m ? `${Number(m[3])} ${MESES[Number(m[2]) - 1]}` : String(f ?? '');
};

// Convierte cualquier formato de datos en una fila por día
const normalizar = (data) => {
  const filas = Array.isArray(data)
    ? data
    : data?.items ?? data?.datos ?? data?.serie ?? data?.data ?? [];

  const porDia = {};
  filas.forEach((d) => {
    const fecha = String(d.fecha ?? d.periodo ?? d.dia ?? d.label ?? d.fecha_transaccion ?? '').slice(0, 10);
    if (!porDia[fecha]) porDia[fecha] = { fecha, ingresos: 0, gastos: 0 };

    // Formato A: columnas separadas
    porDia[fecha].ingresos += num(d.ingresos ?? d.total_ingresos ?? d.ingreso ?? d.total_ingreso);
    porDia[fecha].gastos += num(d.gastos ?? d.total_gastos ?? d.gasto ?? d.total_gasto);

    // Formato B: una fila por tipo (tipo_transaccion + total/monto)
    const tipo = String(d.tipo_transaccion ?? d.tipo ?? '').toUpperCase();
    const monto = num(d.total ?? d.monto ?? d.valor ?? d.cantidad);
    if (tipo.startsWith('INGRESO')) porDia[fecha].ingresos += monto;
    if (tipo.startsWith('GASTO')) porDia[fecha].gastos += monto;
  });

  return { filas, serie: Object.values(porDia).sort((a, b) => (a.fecha > b.fecha ? 1 : -1)) };
};

export const GraficaIngresosGastos = ({ data }) => {
  const isDark = useTheme().theme === 'dark';

  const c = {
    card: isDark ? '#1e1a16' : '#ffffff',
    inner: isDark ? '#14110e' : '#f6f3ee',
    border: isDark ? '#2e2820' : '#ece6dc',
    text: isDark ? '#f2ede4' : '#1c1917',
    muted: isDark ? '#a8a29e' : '#78716c',
    grid: isDark ? '#2e2820' : '#e7e2d9',
    ingreso: '#3b9ad9',
    gasto: '#f5b73d',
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

  const { filas, serie: base } = normalizar(data);
  const rellenar = (lista) => {
    if (lista.length < 2) return lista;
    const mapa = Object.fromEntries(lista.map((d) => [d.fecha, d]));
    const [y1, m1, d1] = lista[0].fecha.split('-').map(Number);
    const [y2, m2, d2] = lista[lista.length - 1].fecha.split('-').map(Number);
    const fin = new Date(y2, m2 - 1, d2);
    const salida = [];
    for (let d = new Date(y1, m1 - 1, d1); d <= fin; d.setDate(d.getDate() + 1)) {
      const f = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
      salida.push(mapa[f] ?? { fecha: f, ingresos: 0, gastos: 0 });
    }
    return salida;
  };

const serie = rellenar(base).map((d) => ({ ...d, nombre: etiqueta(d.fecha) }));

  if (!serie.length) {
    return (
      <div style={card}>
        <h3 style={{ margin: 0 }}>Evolución de ingresos y gastos</h3>
        <p style={{ color: c.muted }}>No hay datos en este periodo.</p>
      </div>
    );
  }

  const totalIng = serie.reduce((s, d) => s + d.ingresos, 0);
  const totalGas = serie.reduce((s, d) => s + d.gastos, 0);
  const balance = totalIng - totalGas;

  // Si llegan filas pero no se reconocen los montos, mostramos los campos que sí llegan
  if (totalIng === 0 && totalGas === 0) {
    console.log('[GraficaIngresosGastos] datos recibidos:', data);
    return (
      <div style={card}>
        <h3 style={{ margin: 0 }}>Evolución de ingresos y gastos</h3>
        <p style={{ color: c.muted, fontSize: 13 }}>
          No reconozco los campos de monto. Campos que llegan:{' '}
          <code>{filas[0] ? Object.keys(filas[0]).join(', ') : '(ninguno)'}</code>
        </p>
      </div>
    );
  }

  const kpi = (titulo, valor, color) => (
    <div title={moneda(valor)} style={{ background: c.inner, border: `1px solid ${c.border}`, borderRadius: 14, padding: '12px 16px', minWidth: 0 }}>
      <span style={{ color: c.muted, fontSize: 11, letterSpacing: '.08em', textTransform: 'uppercase' }}>{titulo}</span>
      <strong style={{ display: 'block', fontSize: 22, marginTop: 4, color, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
        $ {compacto(valor)}
      </strong>
    </div>
  );

  return (
    <div style={card}>
      <h3 style={{ margin: '0 0 16px', fontSize: 18 }}>Evolución de ingresos y gastos</h3>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: 12, marginBottom: 16 }}>
        {kpi('Ingresos', totalIng, c.ingreso)}
        {kpi('Gastos', totalGas, c.gasto)}
        {kpi('Balance', balance, balance >= 0 ? c.ok : c.danger)}
      </div>

      <ResponsiveContainer width="100%" height={280}>
        <AreaChart data={serie} margin={{ top: 10, right: 16, left: 0, bottom: 0 }}>
          <defs>
            <linearGradient id="gradIng" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={c.ingreso} stopOpacity={0.55} />
              <stop offset="100%" stopColor={c.ingreso} stopOpacity={0} />
            </linearGradient>
            <linearGradient id="gradGas" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={c.gasto} stopOpacity={0.55} />
              <stop offset="100%" stopColor={c.gasto} stopOpacity={0} />
            </linearGradient>
          </defs>
          <CartesianGrid stroke={c.grid} strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="nombre" tick={{ fill: c.muted, fontSize: 12 }} axisLine={false} tickLine={false} />
          <YAxis tickFormatter={compacto} width={95} tick={{ fill: c.muted, fontSize: 12 }} axisLine={false} tickLine={false} />          <Tooltip
            formatter={(v) => moneda(v)}
            contentStyle={{ background: c.card, border: `1px solid ${c.border}`, borderRadius: 12, color: c.text }}
            itemStyle={{ color: c.text }}
            labelStyle={{ color: c.muted }}
          />
          <Area type="monotone" dataKey="ingresos" name="Ingresos" stroke={c.ingreso} strokeWidth={3} fill="url(#gradIng)" dot={{ r: 4, fill: c.ingreso, strokeWidth: 0 }} animationDuration={1200} />
          <Area type="monotone" dataKey="gastos" name="Gastos" stroke={c.gasto} strokeWidth={3} fill="url(#gradGas)" dot={{ r: 4, fill: c.gasto, strokeWidth: 0 }} animationDuration={1200} />
        </AreaChart>
      </ResponsiveContainer>

      <div style={{ display: 'flex', gap: 18, justifyContent: 'center', marginTop: 8, color: c.muted, fontSize: 13 }}>
        <span><i style={{ display: 'inline-block', width: 10, height: 10, borderRadius: 99, background: c.ingreso, marginRight: 6 }} />Ingresos</span>
        <span><i style={{ display: 'inline-block', width: 10, height: 10, borderRadius: 99, background: c.gasto, marginRight: 6 }} />Gastos</span>
      </div>
    </div>
  );
};

export default GraficaIngresosGastos;