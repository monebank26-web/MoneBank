import React, { useCallback, useEffect, useState } from 'react';
import { formatMoney, formatFechaConHora } from '../../../core/utils/format';
import { controlParentalDashboardService as service } from '../services/controlParentalDashboardService';
import {
  EVENTO_RELACIONES_ACTUALIZADAS,
  useEstadoControlParental,
} from '../hooks/useEstadoControlParental';
import './ControlParentalDashboardPage.css';
import ControlParentalPage from './ControlParentalPage';
import MesadaPanel from '../components/MesadaPanel';
import ListaAlertasParentales from '../components/ListaAlertasParentales';
import ListaSolicitudesPendientes from '../components/ListaSolicitudesPendientes';
import ConfiguracionLimites from '../components/ConfiguracionLimites';


const ControlParentalDashboardPage = () => {
  const { estado: estadoParental } = useEstadoControlParental();

  const [mostrarVinculacion, setMostrarVinculacion] = useState(false);
  const [hijos, setHijos] = useState([]);
  const [hijoSeleccionado, setHijoSeleccionado] = useState(null);
  const [resumen, setResumen] = useState(null);
  const [transacciones, setTransacciones] = useState([]);
  const [alertas, setAlertas] = useState([]);
  const [solicitudes, setSolicitudes] = useState([]);
  const [limite, setLimite] = useState(null);
  const [cargando, setCargando] = useState(true);
  const [procesandoSolicitud, setProcesandoSolicitud] = useState(false);
  const [guardandoLimite, setGuardandoLimite] = useState(false);
  const [error, setError] = useState('');
  const [mensaje, setMensaje] = useState('');
  const alertasDelHijo = hijoSeleccionado
    ? alertas.filter((alerta) => alerta.id_hijo === hijoSeleccionado.id_usuario)
    : [];
  const solicitudesDelHijo = hijoSeleccionado
    ? solicitudes.filter((solicitud) => (
      solicitud.id_usuario_dependiente === hijoSeleccionado.id_usuario
    ))
    : [];

  const cerrarPanelHijo = () => {
    setHijoSeleccionado(null);
    setResumen(null);
    setTransacciones([]);
    setLimite(null);
    setError('');
    setMensaje('');
  };

  

  const cargar = useCallback(async () => {
    setCargando(true);
    try {
      const [dataHijos, dataAlertas, dataSolicitudes] = await Promise.all([
        service.listarHijos(),
        service.obtenerAlertas().catch(() => []),
        service.listarSolicitudesPendientes().catch(() => []),
      ]);
      setHijos(Array.isArray(dataHijos) ? dataHijos : []);
      setAlertas(Array.isArray(dataAlertas) ? dataAlertas : []);
      setSolicitudes(
        Array.isArray(dataSolicitudes) ? dataSolicitudes : []
      );
    } catch (e) {
      setError(e.message || 'No se pudieron cargar los hijos vinculados.');
    } finally {
      setCargando(false);
    }
  }, []);

  useEffect(() => {
    cargar();
  }, [cargar]);

  useEffect(() => {
    window.addEventListener(EVENTO_RELACIONES_ACTUALIZADAS, cargar);
    return () => {
      window.removeEventListener(EVENTO_RELACIONES_ACTUALIZADAS, cargar);
    };
  }, [cargar]);

  const seleccionarHijo = async (hijo) => {
    setHijoSeleccionado(hijo);
    setError('');
    setMensaje('');
    try {
      const [dataResumen, dataTransacciones, dataLimite] = await Promise.all([
        service.obtenerResumen(hijo.id_usuario),
        service.obtenerTransacciones(hijo.id_usuario),
        service.obtenerLimite(hijo.id_usuario).catch(() => null),
      ]);
      setResumen(dataResumen);
      setTransacciones(Array.isArray(dataTransacciones) ? dataTransacciones : []);
      setLimite(dataLimite || null);
    } catch (e) {
      setError(e.message || 'No se pudo cargar el panel del hijo.');
    }
  };

  const recargarPendientes = async () => {
    const [dataAlertas, dataSolicitudes] = await Promise.all([
      service.obtenerAlertas().catch(() => []),
      service.listarSolicitudesPendientes().catch(() => []),
    ]);
    setAlertas(Array.isArray(dataAlertas) ? dataAlertas : []);
    setSolicitudes(Array.isArray(dataSolicitudes) ? dataSolicitudes : []);
  };

  const aprobarSolicitud = async (idSolicitud) => {
    setProcesandoSolicitud(true);
    setError('');
    setMensaje('');
    try {
      await service.aprobarSolicitud(idSolicitud);
      await recargarPendientes();
      setMensaje('La solicitud se aprobó y el gasto fue registrado.');
    } catch (e) {
      setError(e.message || 'No se pudo aprobar la solicitud.');
    } finally {
      setProcesandoSolicitud(false);
    }
  };

  const rechazarSolicitud = async (idSolicitud) => {
    setProcesandoSolicitud(true);
    setError('');
    setMensaje('');
    try {
      await service.rechazarSolicitud(idSolicitud);
      await recargarPendientes();
      setMensaje('La solicitud se rechazó correctamente.');
    } catch (e) {
      setError(e.message || 'No se pudo rechazar la solicitud.');
    } finally {
      setProcesandoSolicitud(false);
    }
  };

  const guardarLimite = async (datos) => {
    if (!hijoSeleccionado) return;
    setGuardandoLimite(true);
    setError('');
    setMensaje('');
    try {
      const guardado = await service.guardarLimite(
        hijoSeleccionado.id_usuario,
        datos
      );
      setLimite(guardado);
      await recargarPendientes();
      setMensaje('Los límites se guardaron correctamente.');
    } catch (e) {
      setError(e.message || 'No se pudieron guardar los límites.');
    } finally {
      setGuardandoLimite(false);
    }
  };

  if (estadoParental && !estadoParental.puede_ver_control_parental) {
    return (
      <div className="cp-dashboard">
        <section className="cp-empty">
          <h2>Control parental no disponible</h2>
          <p>
            Esta sección solo está disponible para cuentas independientes y
            cuentas con dependientes vinculados. Si tu cuenta está vinculada
            como dependiente, desvincúlala desde «Mi perfil» para volver a
            verla.
          </p>
        </section>
      </div>
    );
  }

  if (cargando) return <div className="cp-dashboard"><p>Cargando control parental...</p></div>;

  return (
    <div className="cp-dashboard">
      <header className="cp-header">
        <div className="cp-dashboard-actions">
         <button
          type="button"
          className="cp-button-primary"
          onClick={() =>
            setMostrarVinculacion((visible) => !visible)
          }
        >
          {mostrarVinculacion
            ? (hijos.length ? 'Volver a mis hijos' : 'Ver mis hijos')
            : (hijos.length ? 'Vincular otra cuenta' : 'Vincular cuenta')}
        </button>
      </div>

        <div>
          <p className="cp-kicker">CONTROL PARENTAL</p>
  
          <h1>Mis cuentas dependientes</h1>
          <p>Consulta y administra las cuentas de tus hijos vinculados.</p>
        </div>
      </header>

      {error && <div className="cp-alert cp-alert-error">{error}</div>}
      {mostrarVinculacion && (<section className="cp-link-section"><ControlParentalPage /></section>)}
      {mensaje && <div className="cp-alert cp-alert-ok">{mensaje}</div>}

      {!hijos.length ? (
        <section className="cp-empty">
          <h2>Aún no tienes hijos vinculados</h2>
          <p>Usa la opción de vinculación para agregar una cuenta dependiente.</p>
        </section>
      ) : (
        <div className="cp-layout">
          <aside className="cp-children-list">
            <h2>Hijos vinculados</h2>
            {hijos.map((hijo) => (
              <button
                type="button"
                key={hijo.id_usuario}
                className={`cp-child-card ${hijoSeleccionado?.id_usuario === hijo.id_usuario ? 'is-selected' : ''}`}
                onClick={() => seleccionarHijo(hijo)}
              >
                <span className="cp-avatar">
                  {(hijo.nombres || 'U').charAt(0).toUpperCase()}
                </span>
                <span className="cp-child-info">
                  <strong>{hijo.nombres} {hijo.apellidos}</strong>
                  <small>{hijo.correo}</small>
                  <small>{formatMoney(hijo.saldo || 0)}</small>
                </span>
              </button>
            ))}
          </aside>

          <main className="cp-detail">
            {!hijoSeleccionado ? (
              <section className="cp-empty cp-empty-detail">
                <h2>Selecciona una cuenta</h2>
                <p>Elige un hijo para consultar su resumen y configurar límites.</p>
              </section>
            ) : (
              <>
                <section className="cp-detail-header">
                  <div className="cp-detail-title">
                    <button
                      type="button"
                      className="cp-back-button"
                      onClick={cerrarPanelHijo}
                    >
                      ← Volver a mis hijos
                    </button>

                    <p className="cp-kicker">
                      CUENTA DEPENDIENTE
                    </p>

                    <h2>
                      {hijoSeleccionado.nombres}
                      {' '}
                      {hijoSeleccionado.apellidos}
                    </h2>

                    <p>{hijoSeleccionado.correo}</p>
                  </div>

                  <div className="cp-balance">
                    <small>Saldo actual</small>

                    <strong>
                      {formatMoney(
                        resumen?.saldo ||
                        hijoSeleccionado.saldo ||
                        0
                      )}
                    </strong>
                  </div>
                </section>

                <ListaAlertasParentales alertas={alertasDelHijo} />

                <ListaSolicitudesPendientes
                  solicitudes={solicitudesDelHijo}
                  onAprobar={aprobarSolicitud}
                  onRechazar={rechazarSolicitud}
                  procesando={procesandoSolicitud}
                />

                <ConfiguracionLimites
                  limite={limite}
                  onGuardar={guardarLimite}
                  guardando={guardandoLimite}
                />

                <MesadaPanel idHijo={hijoSeleccionado.id_usuario} />

                <section className="cp-section">
                  <div className="cp-section-title"><div><h3>Últimas transacciones</h3><p>Solo lectura en esta fase.</p></div></div>
                  {!transacciones.length ? <p className="cp-muted">No hay transacciones registradas.</p> : (
                    <div className="cp-transactions">
                      {transacciones.map((transaccion) => (
                        <div className="cp-transaction" key={transaccion.id_transaccion}>
                          <div><strong>{transaccion.descripcion || 'Movimiento financiero'}</strong><small>{formatFechaConHora(transaccion.fecha)}</small></div>
                          <strong>{formatMoney(transaccion.monto)}</strong>
                        </div>
                      ))}
                    </div>
                  )}
                </section>
              </>
            )}
          </main>
        </div>
      )}
    </div>
  );
};

export default ControlParentalDashboardPage;
