import React, { useCallback, useEffect, useState } from 'react';

import { useDatosPersonales } from '../hooks/useDatosPersonales';
import { useCambiarPassword } from '../hooks/useCambiarPassword';

import { controlParentalService } from '../../controlParental/services/controlParentalServices';
import { authService } from '../../auth/services/authService';

import TarjetaResumenPerfil from '../components/TarjetaResumenPerfil';
import SeccionDatosPersonales from '../components/SeccionDatosPersonales';
import SeccionDesvincularPadre from '../components/SeccionDesvincularPadre';
import SeccionSeguridad from '../components/SeccionSeguridad';
import SeccionApariencia from '../components/SeccionApariencia';
import ModalCambiarPassword from '../components/ModalCambiarPassword';

import './PerfilPage.css';

const PerfilPage = () => {
  const datosPersonales = useDatosPersonales();
  const cambiarPassword = useCambiarPassword();

  const [
    relacionesParentales,
    setRelacionesParentales,
  ] = useState([]);

  const [saldoCuenta, setSaldoCuenta] = useState(0);

  const cargarRelacionesParentales = useCallback(async () => {
    try {
      const relaciones =
        await controlParentalService.obtenerVinculaciones();

      setRelacionesParentales(
        Array.isArray(relaciones)
          ? relaciones
          : []
      );
    } catch (error) {
      console.error(
        'No se pudieron cargar las relaciones parentales:',
        error
      );

      setRelacionesParentales([]);
    }
  }, []);

  useEffect(() => {
    cargarRelacionesParentales();
  }, [cargarRelacionesParentales]);

  const recargarTrasDesvinculacion = useCallback(async () => {
    await cargarRelacionesParentales();
    window.dispatchEvent(
      new Event('monebank:relaciones-actualizadas')
    );
  }, [cargarRelacionesParentales]);

  useEffect(() => {
    authService.obtenerSaldo()
      .then(({ saldo }) => setSaldoCuenta(saldo))
      .catch(() => setSaldoCuenta(0));
  }, []);

  const usuarioId = Number(
    datosPersonales.user?.id ||
      datosPersonales.user?.id_usuario ||
      datosPersonales.user?.usuario_id
  );

  const relacionActiva = (relacion) => {
    return (
      !relacion.estado ||
      relacion.estado === 'ACTIVO'
    );
  };

  const esPadre = relacionesParentales.some(
    (relacion) =>
      relacionActiva(relacion) &&
      Number(relacion.id_usuario_parental) === usuarioId
  );

  const esHijo = relacionesParentales.some(
    (relacion) =>
      relacionActiva(relacion) &&
      Number(relacion.id_usuario_dependiente) === usuarioId
  );

  const relacionComoHijo = relacionesParentales.find(
    (relacion) =>
      relacionActiva(relacion) &&
      Number(relacion.id_usuario_dependiente) === usuarioId
  );

  return (
    <div className="pagina-perfil">
      <header className="encabezado-perfil">
        <h1 className="titulo-perfil">
          Mi perfil
        </h1>

        <p className="subtitulo-perfil">
          Consulta y modifica la información de tu cuenta.
        </p>
      </header>

      <TarjetaResumenPerfil
        user={datosPersonales.user}
        relaciones={relacionesParentales}
        saldoCuenta={saldoCuenta}
      />

      <div className="cuadricula-perfil">
        <div className="columna-perfil columna-perfil--principal">
          <SeccionDatosPersonales
            user={datosPersonales.user}
            relaciones={relacionesParentales}
            esPadre={esPadre}
            esHijo={esHijo}
            editando={datosPersonales.editando}
            setEditando={datosPersonales.setEditando}
            formDatos={datosPersonales.formDatos}
            errorDatos={datosPersonales.errorDatos}
            exitoDatos={datosPersonales.exitoDatos}
            cargandoDatos={datosPersonales.cargandoDatos}
            onChange={datosPersonales.handleChangeDatos}
            onGuardar={datosPersonales.handleGuardarDatos}
            onCancelar={datosPersonales.handleCancelarEdicion}
          />

          <SeccionDesvincularPadre
            relacion={relacionComoHijo}
            onDesvinculado={recargarTrasDesvinculacion}
          />
        </div>

        <div className="columna-perfil columna-perfil--secundaria">
          <SeccionSeguridad
            onCambiarPassword={() =>
              cambiarPassword.setModalPassword(true)
            }
          />

          <SeccionApariencia />
        </div>
      </div>

      <ModalCambiarPassword
        open={cambiarPassword.modalPassword}
        onClose={cambiarPassword.handleCerrarModalPassword}
        formPassword={cambiarPassword.formPassword}
        errorPassword={cambiarPassword.errorPassword}
        exitoPassword={cambiarPassword.exitoPassword}
        cargandoPassword={cambiarPassword.cargandoPassword}
        onChange={cambiarPassword.handleChangePassword}
        onGuardar={cambiarPassword.handleGuardarPassword}
      />
    </div>
  );
};

export default PerfilPage;
