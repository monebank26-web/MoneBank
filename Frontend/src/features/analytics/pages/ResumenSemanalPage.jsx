import React, { useEffect, useMemo, useState } from 'react';
import { ResponsiveContainer, BarChart, Bar, XAxis, Tooltip, Cell } from 'recharts';
import { useTheme } from '../../../core/context/ThemeContext';
import { analyticsService } from '../services/analyticsService';
import { transaccionesService } from '../../transacciones/services/transaccionesService';

const SEMANAS = 4;
const MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];

const pad = (n) => String(n).padStart(2, '0');
const iso = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const corto = (d) => `${d.getDate()} ${MESES[d.getMonth()]}`;

const rangoSemana = (offset) => {
  const hoy = new Date();
  const dia = hoy.getDay();
  const lunes = new Date(hoy.getFullYear(), hoy.getMonth(), hoy.getDate() + (dia === 0 ? -6 : 1 - dia) - offset * 7);
  const domingo = new Date(lunes.getFullYear(), lunes.getMonth(), lunes.getDate() + 6);
  return { lunes, domingo };
};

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

// ---- Lectura flexible de los campos de un movimiento ----
const txFecha = (t) => String(t.fecha ?? t.fecha_transaccion ?? t.fecha_movimiento ?? t.created_at ?? '').slice(0, 10);
const txTipo = (t) => String(t.tipo_transaccion ?? t.tipo ?? '').toLowerCase();
const txEsIngreso = (t) => txTipo(t).startsWith('ingreso');
const txMonto = (t) => Number(t.monto ?? t.valor ?? t.total ?? 0);
const txCategoria = (t) =>
  typeof t.categoria === 'object' && t.categoria
    ? t.categoria.nombre
    : t.categoria ?? t.categoria_nombre ?? t.nombre_categoria ?? '';
const txTitulo = (t) => t.descripcion ?? t.concepto ?? txCategoria(t) ?? 'Movimiento';

const fechaCorta = (s) => {
  const [y, m, d] = s.split('-').map(Number);
  return y ? `${d} ${MESES[m - 1]} ${y}` : '';
};

// Trae TODAS las páginas del historial
const traerTodosLosMovimientos = async () => {
  let pagina = 1;
  let totalPaginas = 1;
  const todos = [];
  do {
    const data = await transaccionesService.obtenerHistorial({ pagina, ordenar_por: 'fecha', orden: 'desc' });
    todos.push(...(data.items || []));
    totalPaginas = data.total_paginas || 1;
    pagina += 1;
  } while (pagina <= totalPaginas && pagina <= 30);
  return todos;
};

export const ResumenSemanalPage = () => {
  const isDark = useTheme().theme === 'dark';
  const [semanas, setSemanas] = useState([]);
  const [movimientos, setMovimientos] = useState([]);
  const [sel, setSel] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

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

  const cargar = async () => {
    try {
      setLoading(true);
      setError(null);

      const [lista, todos] = await Promise.all([
        Promise.all(
          [...Array(SEMANAS)].map(async (_, i) => {
            const { lunes, domingo } = rangoSemana(i);
            const r = await analyticsService.getResumenSemanal(iso(lunes), iso(domingo));
            const ingresos = Number(r?.total_ingresos || 0);
            const gastos = Number(r?.total_gastos || 0);
            return { lunes, domingo, ingresos, gastos, balance: ingresos - gastos };
          })
        ),
        traerTodosLosMovimientos().catch(() => []),
      ]);

      setSemanas(lista);
      setMovimientos(todos);
    } catch (e) {
      setError(e.message || 'Error al cargar el resumen semanal');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    cargar();
  }, []);

  const actual = semanas[sel];
  const anterior = semanas[sel + 1];

  const variacion = useMemo(() => {
    if (!actual || !anterior || anterior.gastos === 0) return null;
    return ((actual.gastos - anterior.gastos) / anterior.gastos) * 100;
  }, [actual, anterior]);

  // Movimientos de la semana elegida (lunes a domingo)
  const movsSemana = useMemo(() => {
    if (!actual) return [];
    const desde = iso(actual.lunes);
    const hasta = iso(actual.domingo);
    return movimientos
      .filter((t) => {
        const f = txFecha(t);
        return f >= desde && f <= hasta;
      })
      .sort((a, b) => (txFecha(b) > txFecha(a) ? 1 : -1));
  }, [actual, movimientos]);

  const dataGrafico = [...semanas].reverse().map((s, idx, arr) => ({
    nombre: corto(s.lunes),
    ingresos: s.ingresos,
    gastos: s.gastos,
    esSel: arr.length - 1 - idx === sel,
  }));

  const card = {
    background: c.card,
    border: `1px solid ${c.border}`,
    borderRadius: 20,
    padding: 24,
    color: c.text,
    boxShadow: '0 10px 30px -15px rgba(245,158,11,.30)',
  };

  const kpi = (titulo, valor, color, icono) => (
    <div className="rs-kpi" title={moneda(valor)} style={{ background: c.inner, border: `1px solid ${c.border}`, borderRadius: 16, padding: 16, minWidth: 0 }}>
      <span style={{ color: c.muted, fontSize: 11, letterSpacing: '.08em', textTransform: 'uppercase' }}>{icono} {titulo}</span>
      <strong style={{ display: 'block', fontSize: 24, marginTop: 8, color, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
        {compacto(valor)}
      </strong>
    </div>
  );

  if (loading) return <div style={{ padding: 24, textAlign: 'center', color: c.text }}>Cargando resumen semanal...</div>;

  if (error)
    return (
      <div style={{ padding: 24, color: c.danger }}>
        <p>{error}</p>
        <button onClick={cargar} style={{ padding: '8px 16px', background: c.brand, border: 0, borderRadius: 10, fontWeight: 700, cursor: 'pointer' }}>
          Reintentar
        </button>
      </div>
    );

  return (
    <div style={{ padding: 24, maxWidth: 900, margin: '0 auto', color: c.text }}>
      <style>{`
        @keyframes rs-in { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
        .rs-anim { animation: rs-in .5s ease both; }
        .rs-kpi { transition: transform .2s; }
        .rs-kpi:hover { transform: translateY(-3px); }
        .rs-tab { transition: all .2s; cursor: pointer; }
        .rs-tab:hover { transform: translateY(-2px); }
      `}</style>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
        <div>
          <h1 style={{ margin: 0, fontSize: '1.75rem' }}>Resumen Semanal</h1>
          <p style={{ margin: '4px 0 0', color: c.muted }}>Cada semana va de lunes a domingo</p>
        </div>
        <button onClick={cargar} style={{ padding: '8px 16px', background: c.brand, color: '#080808', border: 0, borderRadius: 10, fontWeight: 700, cursor: 'pointer' }}>
          Actualizar
        </button>
      </div>

      <div style={{ display: 'flex', gap: 10, marginBottom: 20, flexWrap: 'wrap' }}>
        {semanas.map((s, i) => (
          <button
            key={i}
            className="rs-tab"
            onClick={() => setSel(i)}
            style={{
              padding: '10px 16px',
              borderRadius: 14,
              border: `1px solid ${i === sel ? c.brand : c.border}`,
              background: i === sel ? 'rgba(245,158,11,.15)' : c.card,
              color: i === sel ? c.brand : c.text,
              fontWeight: 600,
              textAlign: 'left',
            }}
          >
            <div style={{ fontSize: 12, opacity: 0.7 }}>{i === 0 ? 'Esta semana' : i === 1 ? 'Semana pasada' : `Hace ${i} semanas`}</div>
            <div style={{ fontSize: 14 }}>{corto(s.lunes)} – {corto(s.domingo)}</div>
          </button>
        ))}
      </div>

      <div className="rs-anim" key={sel} style={card}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
          <h3 style={{ margin: 0, fontSize: 20 }}>
            Del {corto(actual.lunes)} al {corto(actual.domingo)} de {actual.domingo.getFullYear()}
          </h3>
          {variacion !== null && (
            <span
              style={{
                padding: '6px 12px',
                borderRadius: 999,
                fontSize: 12,
                fontWeight: 700,
                color: variacion > 0 ? c.danger : c.ok,
                background: variacion > 0 ? 'rgba(239,68,68,.12)' : 'rgba(16,185,129,.12)',
              }}
            >
              {variacion > 0 ? '▲' : '▼'} {Math.abs(variacion).toFixed(0)}% en gastos vs semana anterior
            </span>
          )}
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(190px, 1fr))', gap: 14, margin: '20px 0' }}>
          {kpi('Ingresos', actual.ingresos, c.ingreso, '↙')}
          {kpi('Gastos', actual.gastos, c.gasto, '↗')}
          {kpi('Balance', actual.balance, actual.balance >= 0 ? c.ok : c.danger, '＝')}
        </div>

        {/* Lista de movimientos de la semana */}
        <h4 style={{ margin: '8px 0 12px', color: c.muted, fontSize: 13, letterSpacing: '.08em', textTransform: 'uppercase' }}>
          Movimientos de la semana ({movsSemana.length})
        </h4>

        {movsSemana.length === 0 ? (
          <p style={{ textAlign: 'center', color: c.muted, margin: '8px 0 0' }}>📊 Sin movimientos en esta semana.</p>
        ) : (
          <ul style={{ listStyle: 'none', margin: 0, padding: 0, display: 'grid', gap: 10 }}>
            {movsSemana.map((t, i) => {
              const ing = txEsIngreso(t);
              const color = ing ? c.ok : c.gasto;
              return (
                <li
                  key={t.id_transaccion ?? t.id ?? i}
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
                    animationDelay: `${i * 50}ms`,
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
                      flexShrink: 0,
                    }}
                  >
                    {ing ? '↙' : '↗'}
                  </div>
                  <div style={{ flex: 1, minWidth: 0, display: 'grid' }}>
                    <b style={{ whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{txTitulo(t)}</b>
                    <small style={{ color: c.muted }}>
                      {txCategoria(t) && txCategoria(t) !== txTitulo(t) ? `${txCategoria(t)} · ` : ''}
                      {fechaCorta(txFecha(t))}
                    </small>
                  </div>
                  <strong title={moneda(txMonto(t))} style={{ color, whiteSpace: 'nowrap' }}>
                    {ing ? '+' : '-'}{compacto(txMonto(t))}
                  </strong>
                </li>
              );
            })}
          </ul>
        )}
      </div>

      <div className="rs-anim" style={{ ...card, marginTop: 20, animationDelay: '.15s' }}>
        <h3 style={{ margin: '0 0 4px', fontSize: 18 }}>Últimas {SEMANAS} semanas</h3>
        <p style={{ margin: '0 0 12px', color: c.muted, fontSize: 13 }}>Ingresos vs. gastos por semana (inicia el lunes)</p>
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={dataGrafico} barGap={6}>
            <XAxis dataKey="nombre" tick={{ fill: c.muted, fontSize: 12 }} axisLine={false} tickLine={false} />
            <Tooltip
              formatter={(v) => moneda(v)}
              cursor={{ fill: 'transparent' }}
              contentStyle={{ background: c.card, border: `1px solid ${c.border}`, borderRadius: 12, color: c.text }}
              itemStyle={{ color: c.text }}
            />
            <Bar dataKey="ingresos" name="Ingresos" radius={[8, 8, 0, 0]} animationDuration={1000}>
              {dataGrafico.map((d, i) => <Cell key={i} fill={c.ingreso} fillOpacity={d.esSel ? 1 : 0.45} />)}
            </Bar>
            <Bar dataKey="gastos" name="Gastos" radius={[8, 8, 0, 0]} animationDuration={1000}>
              {dataGrafico.map((d, i) => <Cell key={i} fill={c.gasto} fillOpacity={d.esSel ? 1 : 0.45} />)}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default ResumenSemanalPage;