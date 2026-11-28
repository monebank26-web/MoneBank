import React, { useEffect, useState } from 'react';
import { formatMoney } from '../../../core/utils/format';
import { controlParentalDependienteService as service } from '../services/controlParentalDependienteService';
import ListaSolicitudesDependiente from '../components/ListaSolicitudesDependiente';
import './ControlParentalDependientePage.css';


const ControlParentalDependientePage = () => {
  const [panel, setPanel] = useState(null);
  const [historial, setHistorial] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [procesando, setProcesando] = useState(false);
  const [error, setError] = useState('');
  const [mensaje, setMensaje] = useState('');

  useEffect(() => {
    const cargar = async () => {
      try {
        const [dataPanel, dataHistorial] = await Promise.all([
          service.obtenerPanel(),
          service.obtenerHistorial().catch(() => []),
        ]);
        setPanel(dataPanel);
        setHistorial(Array.isArray(dataHistorial) ? dataHistorial : []);
      } catch (e) {
        setError(e.message || 'No se pudo cargar tu panel de control parental.');
      } finally {
        setCargando(false);
      }
    };
    cargar();
  }, []);

  const cancelarSolicitud = async (idSolicitud) => {
    setProcesando(true);
    setError('');
    setMensaje('');
    try {
      await service.cancelarSolicitud(idSolicitud);
      const [dataPanel, dataHistorial] = await Promise.all([
        service.obtenerPanel(),
        service.obtenerHistorial().catch(() => []),
      ]);
      setPanel(dataPanel);
      setHistorial(Array.isArray(dataHistorial) ? dataHistorial : []);
      setMensaje('La solicitud se canceló correctamente.');
    } catch (e) {
      setError(e.message || 'No se pudo cancelar la solicitud.');
    } finally {
      setProcesando(false);
    }
  };

  if (cargando) {
    return <div className="cp-dep-page"><p>Cargando control parental...</p></div>;
  }

  return (
    <div className="cp-dep-page">
      <header className="cp-dep-header">
        <p className="cp-kicker">CONTROL PARENTAL</p>
        <h1>Tu cuenta dependiente</h1>
        <p>
          Consulta las reglas configuradas por tu tutor y el estado de tus
          solicitudes de gasto.
        </p>
        {panel?.padre_nombre && (
          <p className="cp-dep-tutor">Tutor: {panel.padre_nombre}</p>
        )}
      </header>

      {error && <div className="cp-alert cp-alert-error">{error}</div>}
      {mensaje && <div className="cp-alert cp-alert-ok">{mensaje}</div>}

      <section className="cp-section">
        <div className="cp-section-title">
          <div>
            <h3>Tus límites</h3>
            <p>Montos definidos para tus gastos semanales y mensuales.</p>
          </div>
        </div>
        {!panel?.limite || panel.limite.estado !== 'ACTIVO' ? (
          <p className="cp-muted">No tienes límites activos.</p>
        ) : (
          <div className="cp-dep-limites">
            <div>
              <small>Semanal</small>
              <strong>{formatMoney(panel.limite.limite_semanal)}</strong>
            </div>
            <div>
              <small>Mensual</small>
              <strong>{formatMoney(panel.limite.limite_mensual)}</strong>
            </div>
            <div>
              <small>Al exceder</small>
              <strong>
                {panel.limite.accion_exceso === 'REQUIERE_APROBACION'
                  ? 'Pedir aprobación'
                  : 'Bloquear gasto'}
              </strong>
            </div>
          </div>
        )}
      </section>

      <section className="cp-section">
        <div className="cp-section-title">
          <div>
            <h3>Solicitudes pendientes</h3>
            <p>Puedes cancelar una solicitud mientras tu tutor no la decide.</p>
          </div>
        </div>
        <ListaSolicitudesDependiente
          solicitudes={panel?.solicitudes_pendientes || []}
          onCancelar={cancelarSolicitud}
          procesando={procesando}
        />
      </section>

      <section className="cp-section">
        <div className="cp-section-title">
          <div>
            <h3>Historial de solicitudes</h3>
            <p>Todas tus solicitudes de gasto y su resultado.</p>
          </div>
        </div>
        <ListaSolicitudesDependiente
          solicitudes={historial}
          onCancelar={cancelarSolicitud}
          procesando={procesando}
        />
      </section>
    </div>
  );
};

export default ControlParentalDependientePage;
