import React from 'react';
import { useTheme } from '../../../core/context/ThemeContext';

const formatoCOP = (v) =>
  new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(v ?? 0);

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

const calcularVariacion = (actual, anterior) => {
  if (!anterior) return null;
  return ((actual - anterior) / Math.abs(anterior)) * 100;
};

const FILAS = [
  { clave: 'ingresos', etiqueta: 'Ingresos', buenoSiSube: true, color: '#3b9ad9' },
  { clave: 'gastos', etiqueta: 'Gastos', buenoSiSube: false, color: '#f5b73d' },
  { clave: 'balance', etiqueta: 'Balance', buenoSiSube: true, color: null },
];

export const ComparativoPeriodo = ({ actual, anterior, rangoAnterior }) => {
  const isDark = useTheme().theme === 'dark';
  if (!actual) return null;

  const c = {
    card: isDark ? '#1e1a16' : '#ffffff',
    inner: isDark ? '#14110e' : '#f6f3ee',
    border: isDark ? '#2e2820' : '#ece6dc',
    text: isDark ? '#f2ede4' : '#1c1917',
    muted: isDark ? '#a8a29e' : '#78716c',
    ok: isDark ? '#34d399' : '#10b981',
    danger: isDark ? '#f87171' : '#ef4444',
  };

  return (
    <section
      style={{
        background: c.card,
        border: `1px solid ${c.border}`,
        borderRadius: 20,
        padding: 24,
        margin: '16px 0',
        color: c.text,
        boxShadow: '0 10px 30px -15px rgba(245,158,11,.30)',
      }}
    >
      <style>{`.cmp-item{transition:transform .2s}.cmp-item:hover{transform:translateY(-3px)}`}</style>

      <h3 style={{ margin: 0, fontSize: 18 }}>Comparativo con el periodo anterior</h3>
      {rangoAnterior && (
        <p style={{ margin: '6px 0 16px', color: c.muted, fontSize: 13 }}>
          Periodo anterior: {rangoAnterior.inicio} – {rangoAnterior.fin}
        </p>
      )}

      {!anterior && (
        <p role="status" style={{ margin: '0 0 16px', padding: '10px 14px', borderRadius: 10, border: '1px solid rgba(245,158,11,.4)', background: 'rgba(245,158,11,.12)', fontSize: 14 }}>
          No hay datos del periodo anterior para comparar.
        </p>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))', gap: 14 }}>
        {FILAS.map(({ clave, etiqueta, buenoSiSube, color }) => {
          const valorActual = actual[clave];
          const valorAnterior = anterior ? anterior[clave] : null;
          const variacion = anterior ? calcularVariacion(valorActual, valorAnterior) : null;

          let colorVar = c.muted;
          let flecha = '';
          if (variacion !== null && variacion !== 0) {
            const sube = variacion > 0;
            colorVar = sube === buenoSiSube ? c.ok : c.danger;
            flecha = sube ? '▲' : '▼';
          }
          const colorValor = color ?? (valorActual >= 0 ? c.ok : c.danger);

          return (
            <div
              key={clave}
              className="cmp-item"
              title={formatoCOP(valorActual)}
              style={{ background: c.inner, border: `1px solid ${c.border}`, borderRadius: 16, padding: 16, minWidth: 0 }}
            >
              <span style={{ color: c.muted, fontSize: 11, letterSpacing: '.08em', textTransform: 'uppercase' }}>{etiqueta}</span>
              <strong style={{ display: 'block', fontSize: 24, margin: '6px 0', color: colorValor, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                {compacto(valorActual)}
              </strong>

              {anterior && (
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
                  <small style={{ color: c.muted }} title={formatoCOP(valorAnterior)}>Antes: {compacto(valorAnterior)}</small>
                  <small
                    style={{
                      color: colorVar,
                      fontWeight: 700,
                      padding: '3px 10px',
                      borderRadius: 999,
                      background: variacion === null || variacion === 0 ? 'transparent' : `${colorVar}22`,
                    }}
                  >
                    {variacion === null ? '—' : `${flecha} ${Math.abs(variacion).toFixed(1)}%`}
                  </small>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
};

export default ComparativoPeriodo;