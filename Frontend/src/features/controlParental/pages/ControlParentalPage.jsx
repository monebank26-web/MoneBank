import React, { useState } from 'react';
import { useAuth } from '../../../core/context/AuthContext';
import { TIPOS_USUARIO } from '../../../core/constants';
import { useControlParental } from '../hooks/useControlParental';
import {
  notificarRelacionesActualizadas,
} from '../hooks/useEstadoControlParental';
import { controlParentalService } from '../services/controlParentalServices';
import ModalCodigoParental from '../components/ModalCodigoParental';
import './ControlParentalPage.css';

const ControlParentalPage = () => {
  const { actualizarUsuario } = useAuth();

  const {
    relaciones,
    cargando,
    error,
    mensaje,
    ejecutar,
  } = useControlParental();

  const [nombreHijo, setNombreHijo] = useState('');
  const [correoHijo, setCorreoHijo] = useState('');
  const [modal, setModal] = useState(null);
  const [cargandoCodigo, setCargandoCodigo] = useState(false);

  const handleSolicitarVinculacion = async (event) => {
    event.preventDefault();

    const resultado = await ejecutar(
      () =>
        controlParentalService.solicitarVinculacion({
          nombreHijo,
          correoHijo,
        }),
      'Código enviado al correo del hijo.'
    );

    if (resultado) {
      setNombreHijo('');
      setCorreoHijo('');
    }
  };


  const handleConfirmarCodigo = async (codigo) => {
    setCargandoCodigo(true);

    try {
      const resultado = await ejecutar(
        () => {
          if (modal === 'vinculacion') {
            return controlParentalService.confirmarVinculacion(codigo);
          }

          return controlParentalService.confirmarDesvinculacion(codigo);
        },
        modal === 'vinculacion'
          ? 'Cuenta vinculada correctamente.'
          : 'Cuenta desvinculada correctamente.'
      );

      if (resultado) {
        if (modal === 'vinculacion') {
          actualizarUsuario({
            id_tipo_usuario: TIPOS_USUARIO.PADRE,
          });
        }
        notificarRelacionesActualizadas();
        setModal(null);
      }

      return resultado;
    } finally {
      setCargandoCodigo(false);
    }
  };

  return (
    <div className="pagina-control-parental">
      <div>
        <h1>Control parental</h1>
        <p>
          Administra las vinculaciones parentales desde esta sección.
        </p>
      </div>

      {error && (
        <div className="error-parental">
          {error}
        </div>
      )}

      {mensaje && (
        <div className="ok-parental">
          {mensaje}
        </div>
      )}

      <section>
        <h2>Vincular cuenta de hijo</h2>

        <form onSubmit={handleSolicitarVinculacion}>
          <input
            type="text"
            placeholder="Nombre del hijo"
            value={nombreHijo}
            onChange={(event) => setNombreHijo(event.target.value)}
            required
          />

          <input
            type="email"
            placeholder="Correo del hijo"
            value={correoHijo}
            onChange={(event) => setCorreoHijo(event.target.value)}
            required
          />

          <button type="submit">
            Enviar código
          </button>
        </form>

        <small>
          El código de seis dígitos será enviado al correo del hijo. Pídeselo y
          escríbelo aquí para confirmar la vinculación.
        </small>
      </section>

      <section>
        <h2>Confirmar vinculación</h2>

        <button
          type="button"
          onClick={() => setModal('vinculacion')}
        >
          Ingresar código de vinculación
        </button>
      </section>

      <section>
        <h2>Vinculaciones activas</h2>

        {cargando && <p>Cargando vinculaciones...</p>}

        {!cargando && relaciones.length === 0 && (
          <p>No hay vinculaciones activas.</p>
        )}

        {!cargando &&
          relaciones.map((relacion) => (
            <div
              className="relacion-parental"
              key={relacion.id_control}
            >
              <p>
                Relación activa
              </p>

              <p>
                Hijo: {relacion.nombre_hijo || 'Hijo vinculado'}
              </p>
            </div>
          ))}
      </section>

          
      <ModalCodigoParental
        abierto={Boolean(modal)}
        titulo={
          modal === 'vinculacion'
            ? 'Confirmar vinculación'
            : 'Confirmar desvinculación'
        }
        descripcion="Escribe el código de seis dígitos recibido por correo."
        cargando={cargandoCodigo}
        onConfirmar={handleConfirmarCodigo}
        onCerrar={() => setModal(null)}
      />
    </div>
  );
};

export default ControlParentalPage;
