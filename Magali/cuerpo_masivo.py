"""
Módulo: cuerpo_masivo.py
Contiene la clase CuerpoMasivo para representar un cuerpo con masa, posición y velocidad.
"""

import numpy as np


class CuerpoMasivo:
    """
    Representa un cuerpo masivo (planeta u otro objeto) en un sistema gravitacional.

    Encapsula los atributos físicos fundamentales: masa, posición vectorial
    y velocidad vectorial en un espacio 2D (plano orbital xy).

    Attributes
    ----------
    nombre : str
        Nombre descriptivo del cuerpo (e.g., 'Tierra').
    masa : float
        Masa del cuerpo en unidades de masa solar (M_sol).
    posicion : np.ndarray
        Vector de posición inicial [x, y] en Unidades Astronómicas (UA).
    velocidad : np.ndarray
        Vector de velocidad inicial [vx, vy] en UA/año.
    color : str
        Color para visualización en matplotlib (e.g., '#1f77b4').
    """

    def __init__(
        self,
        nombre: str,
        masa: float,
        posicion: list | np.ndarray,
        velocidad: list | np.ndarray,
        color: str = "blue",
    ):
        """
        Inicializa un CuerpoMasivo con sus propiedades físicas.

        Parameters
        ----------
        nombre : str
            Nombre del cuerpo celeste.
        masa : float
            Masa en unidades de masa solar (M_sol).
        posicion : list o np.ndarray
            Posición inicial [x, y] en UA.
        velocidad : list o np.ndarray
            Velocidad inicial [vx, vy] en UA/año.
        color : str, optional
            Color matplotlib para la visualización. Default: 'blue'.

        Returns
        -------
        None
        """
        self.nombre = nombre
        self.masa = float(masa)
        self.posicion = np.array(posicion, dtype=float)
        self.velocidad = np.array(velocidad, dtype=float)
        self.color = color

    def estado_inicial(self) -> np.ndarray:
        """
        Devuelve el vector de estado inicial del cuerpo como arreglo 1D.

        El vector de estado concatena posición y velocidad:
        [x, y, vx, vy], que es el formato requerido por el integrador RK4.

        Parameters
        ----------
        Ninguno.

        Returns
        -------
        np.ndarray
            Vector de estado [x, y, vx, vy] de shape (4,).
        """
        return np.concatenate([self.posicion, self.velocidad])

    def __repr__(self) -> str:
        """
        Representación textual del objeto para depuración.

        Returns
        -------
        str
            Cadena con nombre, posición y velocidad del cuerpo.
        """
        return (
            f"CuerpoMasivo(nombre='{self.nombre}', "
            f"pos={self.posicion}, vel={self.velocidad})"
        )
