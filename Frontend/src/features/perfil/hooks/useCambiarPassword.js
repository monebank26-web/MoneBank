import { useEffect, useRef, useState } from 'react';
import { authService } from '../../auth/services/authService';

const validarContrasenaNueva = (contrasena) => {
  if (contrasena.length < 8) {
    return 'La nueva contraseña debe tener al menos 8 caracteres.';
  }

  if (!/[A-Z]/.test(contrasena)) {
    return 'La nueva contraseña debe contener al menos una mayúscula.';
  }

  if (!/[a-z]/.test(contrasena)) {
    return 'La nueva contraseña debe contener al menos una minúscula.';
  }

  if (!/\d/.test(contrasena)) {
    return 'La nueva contraseña debe contener al menos un número.';
  }

  if (!/[^A-Za-z0-9]/.test(contrasena)) {
    return 'La nueva contraseña debe contener al menos un carácter especial.';
  }

  return '';
};

export const useCambiarPassword = () => {
  const [modalPassword, setModalPassword] = useState(false);
  const [formPassword, setFormPassword] = useState({ actual: '', nueva: '', confirmar: '' });
  const [errorPassword, setErrorPassword] = useState('');
  const [exitoPassword, setExitoPassword] = useState('');
  const [cargandoPassword, setCargandoPassword] = useState(false);
  const temporizadorCierre = useRef(null);

  useEffect(() => () => clearTimeout(temporizadorCierre.current), []);

  const handleChangePassword = (e) => {
    setErrorPassword('');
    setExitoPassword('');
    setFormPassword({ ...formPassword, [e.target.name]: e.target.value });
  };

  const handleCerrarModalPassword = () => {
    clearTimeout(temporizadorCierre.current);
    setModalPassword(false);
    setFormPassword({ actual: '', nueva: '', confirmar: '' });
    setErrorPassword('');
    setExitoPassword('');
  };

  const handleGuardarPassword = async (e) => {
    e.preventDefault();
    setErrorPassword('');
    setExitoPassword('');

    if (!formPassword.actual || !formPassword.nueva || !formPassword.confirmar) {
      setErrorPassword('Completa todos los campos.');
      return;
    }

    const mensajeValidacion = validarContrasenaNueva(formPassword.nueva);

    if (mensajeValidacion) {
      setErrorPassword(mensajeValidacion);
      return;
    }

    if (formPassword.nueva !== formPassword.confirmar) {
      setErrorPassword('Las contraseñas nuevas no coinciden.');
      return;
    }

    setCargandoPassword(true);

    try {
      await authService.cambiarPassword(
        formPassword.actual,
        formPassword.nueva
      );

      setExitoPassword('Contraseña actualizada correctamente.');
      temporizadorCierre.current = setTimeout(() => {
        handleCerrarModalPassword();
      }, 1200);
    } catch (err) {
      setErrorPassword(
        err?.message || 'No se pudo actualizar la contraseña.'
      );
    } finally {
      setCargandoPassword(false);
    }
  };

  return {
    modalPassword,
    setModalPassword,
    formPassword,
    errorPassword,
    exitoPassword,
    cargandoPassword,
    handleChangePassword,
    handleCerrarModalPassword,
    handleGuardarPassword,
  };
};
