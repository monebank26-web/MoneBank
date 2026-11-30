import React, { useEffect, useState } from 'react';
import { MONTO_MAXIMO_COP, validarMonto } from '../../../core/utils/validarMonto';
import './ConfiguracionLimites.css';


const valoresPorDefecto = {
  limite_semanal: '',
  limite_mensual: '',
  accion_exceso: 'BLOQUEAR',
  estado: 'ACTIVO',
};

const ConfiguracionLimites = ({ limite, onGuardar, guardando = false }) => {
  const [form, setForm] = useState(valoresPorDefecto);
  const [error, setError] = useState('');

  useEffect(() => {
    setForm({
      limite_semanal: limite?.limite_semanal ?? '',
      limite_mensual: limite?.limite_mensual ?? '',
      accion_exceso: limite?.accion_exceso ?? 'BLOQUEAR',
      estado: limite?.estado ?? 'ACTIVO',
    });
  }, [
    limite?.id_limite,
    limite?.limite_semanal,
    limite?.limite_mensual,
    limite?.accion_exceso,
    limite?.estado,
  ]);

  const cambiar = (campo, valor) => {
    setForm((actual) => ({ ...actual, [campo]: valor }));
  };

  const guardar = (evento) => {
    evento.preventDefault();
    setError('');
    const semanal = validarMonto(form.limite_semanal);
    if (!semanal.valido) { setError(semanal.mensaje); return; }
    const mensual = validarMonto(form.limite_mensual);
    if (!mensual.valido) { setError(mensual.mensaje); return; }
    onGuardar({
      limite_semanal: semanal.monto,
      limite_mensual: mensual.monto,
      accion_exceso: form.accion_exceso,
      estado: form.estado,
    });
  };

  return (
    <section className="cp-section" aria-label="Configuración de límites">
      <div className="cp-section-title">
        <div>
          <h3>Límites de gasto</h3>
          <p>Define cuándo se bloquea un gasto o se pide tu aprobación.</p>
        </div>
      </div>

      <form className="cp-limite-form" onSubmit={guardar}>
        <label className="cp-limite-campo">
          <span>Límite semanal</span>
          <input
            className="campo-entrada"
            type="number"
            min="0.01" max={MONTO_MAXIMO_COP} step="0.01" inputMode="decimal"
            required
            value={form.limite_semanal}
            onChange={(e) => cambiar('limite_semanal', e.target.value)}
          />
        </label>

        <label className="cp-limite-campo">
          <span>Límite mensual</span>
          <input
            className="campo-entrada"
            type="number"
            min="0.01" max={MONTO_MAXIMO_COP} step="0.01" inputMode="decimal"
            required
            value={form.limite_mensual}
            onChange={(e) => cambiar('limite_mensual', e.target.value)}
          />
        </label>

        <label className="cp-limite-campo">
          <span>Al superar el límite</span>
          <select
            className="campo-entrada"
            value={form.accion_exceso}
            onChange={(e) => cambiar('accion_exceso', e.target.value)}
          >
            <option value="BLOQUEAR">Bloquear el gasto</option>
            <option value="REQUIERE_APROBACION">
              Pedir mi aprobación
            </option>
          </select>
        </label>

        <label className="cp-limite-campo">
          <span>Estado</span>
          <select
            className="campo-entrada"
            value={form.estado}
            onChange={(e) => cambiar('estado', e.target.value)}
          >
            <option value="ACTIVO">Activo</option>
            <option value="INACTIVO">Inactivo</option>
          </select>
        </label>

        {error && <p className="cp-limite-error" role="alert">{error}</p>}

        <button
          type="submit"
          className="cp-button-primary"
          disabled={guardando}
        >
          {guardando ? 'Guardando...' : 'Guardar límites'}
        </button>
      </form>

      <p className="cp-muted cp-limite-nota">
        Con “Pedir mi aprobación”, el gasto queda pendiente y no descuenta
        el saldo hasta que lo apruebes.
      </p>
    </section>
  );
};

export default ConfiguracionLimites;
