import { useCallback, useEffect, useState } from 'react';
import { useAuth } from '../../../core/context/AuthContext';
import { controlParentalService } from '../services/controlParentalServices';
import { controlParentalDashboardService } from '../services/controlParentalDashboardService';

export const useControlParental = () => {
  const { user } = useAuth();
  const [relaciones, setRelaciones] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState('');
  const [mensaje, setMensaje] = useState('');

  const cargar = useCallback(async () => {
    try {
      setCargando(true);
      setError('');

      const [data, hijos] = await Promise.all([
        controlParentalService.obtenerVinculaciones(),
        controlParentalDashboardService.listarHijos().catch(() => []),
      ]);

      const nombresPorId = new Map(
        (Array.isArray(hijos) ? hijos : []).map((hijo) => [
          Number(hijo.id_usuario),
          `${hijo.nombres || ''} ${hijo.apellidos || ''}`.trim(),
        ])
      );

      setRelaciones(
        (Array.isArray(data) ? data : []).map((relacion) => ({
          ...relacion,
          nombre_hijo:
            relacion.nombre_hijo ||
            nombresPorId.get(
              Number(relacion.id_usuario_dependiente)
            ) ||
            (Number(relacion.id_usuario_dependiente) ===
            Number(user?.id || user?.id_usuario || user?.usuario_id)
              ? `${user?.nombres || ''} ${user?.apellidos || ''}`.trim()
              : '') ||
            'Hijo vinculado',
        }))
      );
    } catch (e) {
      setError(e.message || 'No se pudieron cargar las vinculaciones.');
    } finally {
      setCargando(false);
    }
  }, [user]);

  useEffect(() => {
    cargar();
  }, [cargar]);

  const ejecutar = async (fn, mensajeExito) => {
    try {
      setError('');
      setMensaje('');

      await fn();

      setMensaje(mensajeExito);
      await cargar();

      return true;
    } catch (e) {
      setError(e.message || 'No se pudo completar la operación.');
      return false;
    }
  };

  return {
    relaciones,
    cargando,
    error,
    mensaje,
    cargar,
    ejecutar,
  };
};
