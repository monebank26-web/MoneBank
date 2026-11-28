import { useCallback, useEffect, useState } from 'react';
import { useAuth } from '../../../core/context/AuthContext';
import { TIPOS_USUARIO } from '../../../core/constants';
import { controlParentalService } from '../services/controlParentalServices';

export const EVENTO_RELACIONES_ACTUALIZADAS =
  'monebank:relaciones-actualizadas';

export const notificarRelacionesActualizadas = () => {
  window.dispatchEvent(new Event(EVENTO_RELACIONES_ACTUALIZADAS));
};

const estadoDesdeSesion = (user) => {
  const tipo = Number(user?.id_tipo_usuario);
  const esHijo = tipo === TIPOS_USUARIO.HIJO;

  return {
    id_tipo_usuario: user?.id_tipo_usuario ?? null,
    estado: esHijo ? 'hijo' : 'independiente',
    es_padre: tipo === TIPOS_USUARIO.PADRE,
    es_hijo: esHijo,
    puede_ver_control_parental: !esHijo,
  };
};

/**
 * Única fuente de verdad para decidir si la cuenta ve Control parental.
 * El backend resuelve el estado a partir del tipo real y de los vínculos
 * activos, de modo que el localStorage nunca queda desactualizado.
 */
export const useEstadoControlParental = () => {
  const { user } = useAuth();
  const [estado, setEstado] = useState(null);
  const [cargando, setCargando] = useState(true);

  const cargar = useCallback(async () => {
    if (!user) {
      setEstado(null);
      setCargando(false);
      return;
    }

    try {
      const respuesta = await controlParentalService.obtenerEstado();
      setEstado(respuesta);
    } catch (error) {
      setEstado(estadoDesdeSesion(user));
    } finally {
      setCargando(false);
    }
  }, [user?.id, user?.id_tipo_usuario]);

  useEffect(() => {
    cargar();
  }, [cargar]);

  useEffect(() => {
    window.addEventListener(EVENTO_RELACIONES_ACTUALIZADAS, cargar);
    return () => {
      window.removeEventListener(
        EVENTO_RELACIONES_ACTUALIZADAS,
        cargar
      );
    };
  }, [cargar]);

  return { estado, cargando, recargar: cargar };
};
