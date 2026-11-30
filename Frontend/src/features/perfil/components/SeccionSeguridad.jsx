import React from 'react';
import { Icon } from '@iconify/react';

const SeccionSeguridad = ({ onCambiarPassword }) => {
  return (
    <section className="tarjeta-seccion-perfil tarjeta-seguridad-perfil">
      <div className="encabezado-seccion-perfil">
        <div className="titulo-con-icono-perfil">
          <span className="icono-tarjeta-perfil">
            <Icon icon="mdi:shield-lock-outline" />
          </span>

          <div>
            <h3 className="titulo-seccion-perfil">
              Seguridad
            </h3>

            <p className="subtitulo-seccion-perfil">
              Resguardo de tu cuenta
            </p>
          </div>
        </div>
      </div>

      <div className="fila-dato-perfil fila-seguridad-perfil">
        <div className="dato-seguridad-perfil">
          <span className="etiqueta-dato-perfil">
            <Icon icon="mdi:key-outline" className="icono-fila-perfil" />
            Contraseña
          </span>

          <span className="estado-protegido-perfil">
            • Protegida
          </span>
        </div>

        <p className="descripcion-seguridad-perfil">
          Actualiza tu contraseña periódicamente para mantener
          tu cuenta segura.
        </p>
      </div>

      <button
        type="button"
        className="boton-dorado-perfil"
        onClick={onCambiarPassword}
      >
        <Icon icon="mdi:lock-reset" />
        Cambiar contraseña
      </button>
    </section>
  );
};

export default SeccionSeguridad;
