import React, { useState, useMemo } from 'react';
import { Icon } from '@iconify/react';
import { useLimites } from '../hooks/useLimites';
import TarjetaLimite from '../components/TarjetaLimite';
import TarjetaNuevoLimite from '../components/TarjetaNuevoLimite';
import ResumenPresupuesto from '../components/ResumenPresupuesto';
import EstadoBlindaje from '../components/EstadoBlindaje';
import ListaAlertas from '../components/ListaAlertas';
import ModalCrearLimite from '../components/ModalCrearLimite';
import './LimitesPage.css';

// Resumen del ciclo: solo límites MENSUALES (el tope global es mensual)
const calcularResumen = (limites) => {
  const mensuales = limites.filter((l) => l.periodo === 'MENSUAL');
  const tope = mensuales.reduce((s, l) => s + (Number(l.monto_limite) || 0), 0);
  const consumido = mensuales.reduce((s, l) => s + (Number(l.gasto_actual) || 0), 0);
  const hoy = new Date();
  const finMes = new Date(hoy.getFullYear(), hoy.getMonth() + 1, 0);
  return {
    tope,
    consumido,
    margen: tope - consumido,
    porcentaje: tope > 0 ? (consumido / tope) * 100 : 0,
    diasRestantes: finMes.getDate() - hoy.getDate(),
    enExceso: limites.filter((l) => Number(l.porcentaje_usado) >= 100).length,
  };
};

const LimitesPage = () => {
  const { limites, alertas, loading, error, crear, recargar } = useLimites();
  const [modalCrear, setModalCrear] = useState(false);
  const resumen = useMemo(() => calcularResumen(limites), [limites]);

  return (
    <div className="pagina-limites">
      <div className="encabezado-limites">
        <div>
          <span className="eyebrow-limites">Gobernanza financiera</span>
          <h1 className="titulo-pagina">Mis límites</h1>
          <p className="subtitulo-pagina">
            Controla cuánto puedes gastar por categoría en cada período y cuida tu solvencia.
          </p>
        </div>
        <button className="boton-principal-pequeno" onClick={() => setModalCrear(true)}>
          <Icon icon="mdi:plus" width="18" /> Nuevo límite
        </button>
      </div>

      {error && (
        <div className="error-formulario">
          No se pudieron cargar tus límites: {error}
          <button className="boton-reintentar" onClick={recargar}>Reintentar</button>
        </div>
      )}

      {!error && !loading && limites.length > 0 && (
        <div className="resumen-limites">
          <ResumenPresupuesto {...resumen} />
          <EstadoBlindaje enExceso={resumen.enExceso} porcentaje={resumen.porcentaje} tope={resumen.tope} />
        </div>
      )}

      {!error && !loading && alertas.length > 0 && <ListaAlertas alertas={alertas} />}

      {loading ? (
        <p className="cargando-pagina">Cargando límites...</p>
      ) : !error && limites.length === 0 ? (
        <div className="limites-sin-contenido">
          <h3>No tienes límites aún</h3>
          <p>Crea un límite de gasto y te avisamos cuando estés cerca del tope.</p>
          <button className="boton-principal" onClick={() => setModalCrear(true)}>Crear mi primer límite</button>
        </div>
      ) : (
        <>
          <div className="titulo-seccion-limites">
            <h2>Límites configurados</h2>
            <span className="chip-limites">
              {limites.length} {limites.length === 1 ? 'activo' : 'activos'}
            </span>
          </div>
          <div className="lista-limites">
            {limites.map((limite) => (
              <TarjetaLimite key={limite.id_ahorro} limite={limite} />
            ))}
            <TarjetaNuevoLimite onClick={() => setModalCrear(true)} />
          </div>
        </>
      )}

      <ModalCrearLimite open={modalCrear} onClose={() => setModalCrear(false)} onCrear={crear} />
    </div>
  );
};

export default LimitesPage;