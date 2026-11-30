import React from 'react';
import { Icon } from '@iconify/react';
import { ROLES } from '../../../core/constants';
import { formatMoney } from '../../../core/utils/format';

const TarjetaResumenPerfil = ({
  user,
  relaciones = [],
  saldoCuenta,
}) => {
  const nombreCompleto =
    user?.nombre ||
    `${user?.nombres || ''} ${user?.apellidos || ''}`.trim() ||
    'Usuario';

  const correo =
    user?.email ||
    user?.correo ||
    '';

  const inicial =
    nombreCompleto.charAt(0).toUpperCase();

  const usuarioId = Number(
    user?.id ||
    user?.id_usuario ||
    user?.usuario_id
  );

  const relacionEstaActiva = (relacion) => {
    return (
      !relacion.estado ||
      relacion.estado === 'ACTIVO'
    );
  };

  const esPadre = relaciones.some(
    (relacion) =>
      relacionEstaActiva(relacion) &&
      Number(relacion.id_usuario_parental) === usuarioId
  );

  const esHijo = relaciones.some(
    (relacion) =>
      relacionEstaActiva(relacion) &&
      Number(relacion.id_usuario_dependiente) === usuarioId
  );

  let tipoCuenta = 'Cuenta normal';
  let claseTipoCuenta = 'normal';

  if (user?.rol === ROLES.ADMIN) {
    tipoCuenta = 'Administrador';
    claseTipoCuenta = 'administrador';
  } else if (esPadre && esHijo) {
    tipoCuenta = 'Cuenta padre e hijo';
    claseTipoCuenta = 'mixta';
  } else if (esPadre) {
    tipoCuenta = 'Cuenta padre';
    claseTipoCuenta = 'padre';
  } else if (esHijo) {
    tipoCuenta = 'Cuenta hijo';
    claseTipoCuenta = 'hijo';
  }

  const saldo = saldoCuenta ?? user?.saldoCuenta ?? 0;

  return (
    <section className="tarjeta-resumen-perfil" aria-label="Resumen de la cuenta">
      <div className="avatar-resumen-perfil">
        <span className="avatar-inicial-perfil">
          {inicial}
        </span>

        <span
          className="indicador-activo-perfil"
          aria-hidden="true"
        />
      </div>

      <div className="info-resumen-perfil">
        <div className="identidad-resumen-perfil">
          <h2 className="nombre-resumen-perfil">
            {nombreCompleto}
          </h2>

          <span
            className={`chip-tipo-cuenta-perfil chip-tipo-cuenta-perfil--${claseTipoCuenta}`}
          >
            • {tipoCuenta}
          </span>
        </div>

        <p className="correo-resumen-perfil">
          <Icon icon="mdi:at" className="icono-correo-perfil" />

          <span>{correo || 'No disponible'}</span>
        </p>
      </div>

      {user?.rol !== ROLES.ADMIN && (
        <div className="saldo-resumen-perfil">
          <p className="etiqueta-saldo-perfil">
            Saldo en mi cuenta
          </p>

          <div className="valor-saldo-perfil">
            <span className="monto-saldo-perfil">
              {formatMoney(saldo)}
            </span>

            <span className="moneda-saldo-perfil">COP</span>
          </div>
        </div>
      )}
    </section>
  );
};

export default TarjetaResumenPerfil;
