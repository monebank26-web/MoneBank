from abc import ABC, abstractmethod


class LimiteParentalRepository(ABC):
    @abstractmethod
    def obtener_por_control(self, id_control): ...

    @abstractmethod
    def obtener_activo_por_dependiente(self, id_usuario_dependiente): ...

    @abstractmethod
    def guardar(self, limite): ...

    @abstractmethod
    def actualizar(self, limite): ...

    @abstractmethod
    def desactivar_por_control(self, id_control): ...

    @abstractmethod
    def obtener_consumo(self, id_cuenta, fecha_desde, fecha_hasta, id_categoria=None): ...
