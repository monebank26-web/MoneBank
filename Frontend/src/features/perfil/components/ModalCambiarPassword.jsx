import React from 'react';
import Modal from '../../../shared/components/Modal';
import CampoContrasena from '../../../shared/components/CampoContrasena';

const ModalCambiarPassword = ({
  open,
  onClose,
  formPassword,
  errorPassword,
  exitoPassword,
  cargandoPassword,
  onChange,
  onGuardar,
}) => {
  return (
    <Modal open={open} onClose={onClose} title="Cambiar contraseña">
      <form className="formulario-perfil" onSubmit={onGuardar}>
        <div className="grupo-campo">
          <label className="etiqueta-campo" htmlFor="password-actual">
            Contraseña actual
          </label>

          <CampoContrasena
            id="password-actual"
            className="campo-entrada"
            name="actual"
            autoComplete="current-password"
            placeholder="••••••••"
            value={formPassword.actual}
            onChange={onChange}
            required
          />
        </div>

        <div className="grupo-campo">
          <label className="etiqueta-campo" htmlFor="password-nueva">
            Nueva contraseña
          </label>

          <CampoContrasena
            id="password-nueva"
            className="campo-entrada"
            name="nueva"
            autoComplete="new-password"
            placeholder="••••••••"
            value={formPassword.nueva}
            onChange={onChange}
            required
          />
        </div>

        <div className="grupo-campo">
          <label className="etiqueta-campo" htmlFor="password-confirmar">
            Confirmar nueva contraseña
          </label>

          <CampoContrasena
            id="password-confirmar"
            className="campo-entrada"
            name="confirmar"
            autoComplete="new-password"
            placeholder="••••••••"
            value={formPassword.confirmar}
            onChange={onChange}
            required
          />
        </div>

        {errorPassword && <p className="error-autenticacion">{errorPassword}</p>}
        {exitoPassword && <p className="mensaje-exito-perfil">{exitoPassword}</p>}

        <div className="acciones-formulario-perfil">
          <button type="submit" className="boton-principal-perfil" disabled={cargandoPassword}>
            {cargandoPassword ? 'Guardando...' : 'Actualizar contraseña'}
          </button>
        </div>
      </form>
    </Modal>
  );
};

export default ModalCambiarPassword;
