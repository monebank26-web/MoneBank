from abc import ABC, abstractmethod


class SolicitudGastoRepository(ABC):
    @abstractmethod
    def crear(self, solicitud): ...

    @abstractmethod
    def obtener_por_id(self, id_solicitud): ...

    @abstractmethod
    def actualizar(self, solicitud): ...

    @abstractmethod
    def listar_pendientes_por_dependiente(self, id_usuario_dependiente): ...

    @abstractmethod
    def listar_pendientes_por_padre(self, id_usuario_parental): ...

    @abstractmethod
    def listar_por_dependiente(self, id_usuario_dependiente, estado=None): ...

    @abstractmethod
    def listar_por_padre(self, id_usuario_parental, estado=None): ...

    @abstractmethod
    def cancelar_pendientes_por_control(self, id_control): ...

    @abstractmethod
    def existe_solicitud_aprobada(self, id_transaccion): ...
