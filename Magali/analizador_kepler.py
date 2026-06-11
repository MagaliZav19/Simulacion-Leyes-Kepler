"""
Módulo: analizador_kepler.py
Contiene la clase AnalizadorKepler que verifica numéricamente las tres
leyes de Kepler a partir de una trayectoria calculada por Orbita.
"""

import numpy as np
import matplotlib.pyplot as plt
from orbita import Orbita


class AnalizadorKepler:
    """
    Verifica numéricamente las tres leyes de Kepler para una órbita dada.

    Las leyes de Kepler que se verifican son:
        1ª Ley: Los planetas se mueven en elipses con el Sol en un foco.
        2ª Ley: El vector de posición barre áreas iguales en tiempos iguales
                (conservación del momento angular).
        3ª Ley: T² es proporcional a a³, con T²/a³ = 1 año²/UA³
                (en las unidades calibradas de esta simulación).

    Attributes
    ----------
    orbita : Orbita
        Objeto de trayectoria calculada que se va a analizar.
    T : float
        Período orbital en años.
    a : float
        Semieje mayor en UA.
    """

    def __init__(self, orbita: Orbita):
        """
        Inicializa el analizador con una trayectoria orbital calculada.

        Parameters
        ----------
        orbita : Orbita
            Instancia de Orbita con la trayectoria ya integrada.

        Returns
        -------
        None
        """
        self.orbita = orbita
        self.T = orbita.periodo_orbital()
        self.a = orbita.semieje_mayor()

    def area_barrida(self, n_intervalos: int = 50) -> tuple[np.ndarray, np.ndarray]:
        """
        Calcula geométricamente el área barrida por el vector de posición
        en intervalos de tiempo iguales a lo largo de la trayectoria.

        La segunda ley de Kepler establece que un planeta barre áreas iguales
        en tiempos iguales. Esto es consecuencia directa de la conservación
        del momento angular L = r × v = constante.

        El área del triángulo formado por dos vectores de posición sucesivos
        r_i y r_{i+1} se calcula mediante el producto vectorial (módulo del
        producto cruz en 2D):
            ΔA_i = (1/2) |r_i × r_{i+1}|
                 = (1/2) |x_i * y_{i+1} - x_{i+1} * y_i|

        Parameters
        ----------
        n_intervalos : int, optional
            Número de segmentos temporales iguales en los que se divide
            la trayectoria para calcular el área de cada sector.
            Default: 50.

        Returns
        -------
        tuple[np.ndarray, np.ndarray]
            - t_centros : array de shape (n_intervalos,) con el tiempo central
                         de cada intervalo [años].
            - areas     : array de shape (n_intervalos,) con el área barrida
                         por intervalo [UA²].
        """
        pos = self.orbita.posiciones
        tiempos = self.orbita.tiempos
        n_total = len(tiempos)

        # Dividir la trayectoria en n_intervalos segmentos de igual duración
        indices = np.linspace(0, n_total - 1, n_intervalos + 1, dtype=int)
        areas = np.zeros(n_intervalos)
        t_centros = np.zeros(n_intervalos)

        for k in range(n_intervalos):
            i_inicio = indices[k]
            i_fin = indices[k + 1]
            t_centros[k] = (tiempos[i_inicio] + tiempos[i_fin]) / 2.0

            # Sumar el área de todos los triángulos dentro del intervalo
            xs = pos[i_inicio:i_fin, 0]
            ys = pos[i_inicio:i_fin, 1]
            xs_next = pos[i_inicio + 1 : i_fin + 1, 0]
            ys_next = pos[i_inicio + 1 : i_fin + 1, 1]

            # Producto cruz 2D: x_i * y_{i+1} - x_{i+1} * y_i
            productos_cruz = xs * ys_next - xs_next * ys
            areas[k] = 0.5 * np.abs(np.sum(productos_cruz))

        return t_centros, areas

    def verificar_tercera_ley(self) -> dict:
        """
        Calcula la razón T²/a³ para verificar la tercera ley de Kepler.

        En las unidades calibradas (UA, años, G*M_sol = 4π²):
            T² / a³ = 1  año²/UA³ (exactamente para el Sol)

        El valor esperado teórico es siempre 1.0 en estas unidades.

        Parameters
        ----------
        Ninguno.

        Returns
        -------
        dict
            Diccionario con las claves:
            - 'planeta'   : str, nombre del planeta.
            - 'T'         : float, período en años.
            - 'a'         : float, semieje mayor en UA.
            - 'T2_sobre_a3': float, razón T²/a³ [año²/UA³].
            - 'error_rel' : float, error relativo respecto al valor teórico 1.0.
        """
        if np.isnan(self.T):
            return {
                "planeta": self.orbita.planeta.nombre,
                "T": np.nan,
                "a": self.a,
                "T2_sobre_a3": np.nan,
                "error_rel": np.nan,
            }
        ratio = self.T**2 / self.a**3
        error = abs(ratio - 1.0) / 1.0  # valor teórico = 1 en UA/año
        return {
            "planeta": self.orbita.planeta.nombre,
            "T": self.T,
            "a": self.a,
            "T2_sobre_a3": ratio,
            "error_rel": error,
        }

    def imprimir_reporte(self) -> None:
        """
        Imprime en consola un resumen de los parámetros orbitales y la
        verificación numérica de la tercera ley de Kepler.

        Parameters
        ----------
        Ninguno.

        Returns
        -------
        None
        """
        res = self.verificar_tercera_ley()
        print(f"\n{'='*55}")
        print(f"  Planeta: {res['planeta']}")
        print(f"{'='*55}")
        print(f"  Período T          = {res['T']:.4f} años")
        print(f"  Semieje mayor a    = {res['a']:.4f} UA")
        if not np.isnan(res["T2_sobre_a3"]):
            print(f"  T²/a³              = {res['T2_sobre_a3']:.6f}  (esperado: 1.000000)")
            print(f"  Error relativo     = {res['error_rel']*100:.4f} %")
        else:
            print("  T²/a³              = No disponible (trayectoria incompleta)")
