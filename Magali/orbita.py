"""
Módulo: orbita.py
Contiene la clase Orbita que integra numéricamente la trayectoria de un planeta
alrededor de una estrella central usando Runge-Kutta de 4º orden (RK4).
"""

import numpy as np
from cuerpo_masivo import CuerpoMasivo


# Constante gravitacional calibrada: G * M_sol = 4π² UA³/año²
GM_SOL = 4.0 * np.pi**2  # UA³/año²


class Orbita:
    """
    Calcula y almacena la trayectoria orbital de un CuerpoMasivo alrededor
    de una masa central (estrella), usando integración numérica RK4.

    La fuerza gravitacional sobre el planeta en posición r es:
        F = -GM * m / |r|³ * r
    lo que da la aceleración:
        a = -GM / |r|³ * r

    El sistema de EDOs de primer orden para el integrador es:
        dy/dt = f(t, y)  donde y = [x, y, vx, vy]
        dy[0]/dt = vx
        dy[1]/dt = vy
        dy[2]/dt = -GM * x / r³
        dy[3]/dt = -GM * y / r³

    Attributes
    ----------
    planeta : CuerpoMasivo
        El cuerpo orbitante cuya trayectoria se calcula.
    GM : float
        Producto G * M_estrella en UA³/año².
    dt : float
        Paso de tiempo en años.
    n_pasos : int
        Número total de pasos de integración.
    tiempos : np.ndarray
        Array de tiempos [años] de shape (n_pasos+1,).
    posiciones : np.ndarray
        Array de posiciones [[x,y], ...] de shape (n_pasos+1, 2).
    velocidades : np.ndarray
        Array de velocidades [[vx,vy], ...] de shape (n_pasos+1, 2).
    """

    def __init__(
        self,
        planeta: CuerpoMasivo,
        masa_central: float = 1.0,
        dt: float = 0.001,
        n_pasos: int = 10000,
    ):
        """
        Inicializa la Orbita y ejecuta la integración RK4.

        Parameters
        ----------
        planeta : CuerpoMasivo
            El planeta a simular. Se usa su estado inicial como condición inicial.
        masa_central : float, optional
            Masa de la estrella central en unidades de M_sol. Default: 1.0 (Sol).
        dt : float, optional
            Paso de tiempo de integración en años. Default: 0.001.
        n_pasos : int, optional
            Número de pasos de integración. Default: 10000.

        Returns
        -------
        None
            Los resultados se almacenan en self.tiempos, self.posiciones,
            self.velocidades.
        """
        self.planeta = planeta
        self.GM = GM_SOL * masa_central
        self.dt = dt
        self.n_pasos = n_pasos

        # Ejecutar la integración al momento de instanciar
        self.tiempos, self.posiciones, self.velocidades = self._integrar_rk4()

    def _derivadas(self, t: float, estado: np.ndarray) -> np.ndarray:
        """
        Calcula las derivadas del vector de estado bajo gravedad newtoniana.

        Implementa el lado derecho de las ecuaciones de movimiento:
            d/dt [x, y, vx, vy] = [vx, vy, -GM*x/r³, -GM*y/r³]

        Parameters
        ----------
        t : float
            Tiempo actual en años (no utilizado explícitamente porque la
            fuerza gravitacional es autónoma, pero se incluye por compatibilidad
            con la firma estándar de integradores de EDOs).
        estado : np.ndarray
            Vector de estado [x, y, vx, vy] de shape (4,).

        Returns
        -------
        np.ndarray
            Derivadas [vx, vy, ax, ay] de shape (4,).
        """
        x, y, vx, vy = estado
        r = np.sqrt(x**2 + y**2)
        if r < 1e-10:
            raise ValueError(
                f"Colisión detectada: |r| = {r:.2e} UA para {self.planeta.nombre}"
            )
        r3 = r**3
        ax = -self.GM * x / r3
        ay = -self.GM * y / r3
        return np.array([vx, vy, ax, ay])

    def _paso_rk4(self, t: float, estado: np.ndarray) -> np.ndarray:
        """
        Ejecuta un solo paso del método Runge-Kutta de 4º orden.

        El método RK4 combina cuatro evaluaciones de la derivada para
        estimar el siguiente estado con error de truncación local O(h⁵):

            k1 = f(t,       y)
            k2 = f(t+h/2,   y + h/2 * k1)
            k3 = f(t+h/2,   y + h/2 * k2)
            k4 = f(t+h,     y + h * k3)
            y_next = y + h/6 * (k1 + 2*k2 + 2*k3 + k4)

        Parameters
        ----------
        t : float
            Tiempo actual en años.
        estado : np.ndarray
            Vector de estado actual [x, y, vx, vy] de shape (4,).

        Returns
        -------
        np.ndarray
            Vector de estado en t + dt, de shape (4,).
        """
        h = self.dt
        k1 = self._derivadas(t, estado)
        k2 = self._derivadas(t + h / 2, estado + h / 2 * k1)
        k3 = self._derivadas(t + h / 2, estado + h / 2 * k2)
        k4 = self._derivadas(t + h, estado + h * k3)
        return estado + (h / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)

    def _integrar_rk4(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Integra la trayectoria completa usando RK4 durante n_pasos pasos.

        Parte del estado inicial del planeta y avanza en el tiempo
        acumulando posiciones y velocidades.

        Parameters
        ----------
        Ninguno.

        Returns
        -------
        tuple[np.ndarray, np.ndarray, np.ndarray]
            - tiempos   : array de shape (n_pasos+1,) con los instantes [años].
            - posiciones: array de shape (n_pasos+1, 2) con [x, y] en UA.
            - velocidades: array de shape (n_pasos+1, 2) con [vx, vy] en UA/año.
        """
        n = self.n_pasos
        tiempos = np.zeros(n + 1)
        posiciones = np.zeros((n + 1, 2))
        velocidades = np.zeros((n + 1, 2))

        estado = self.planeta.estado_inicial()
        tiempos[0] = 0.0
        posiciones[0] = estado[:2]
        velocidades[0] = estado[2:]

        for i in range(n):
            t = tiempos[i]
            estado = self._paso_rk4(t, estado)
            tiempos[i + 1] = t + self.dt
            posiciones[i + 1] = estado[:2]
            velocidades[i + 1] = estado[2:]

        return tiempos, posiciones, velocidades

    def periodo_orbital(self) -> float:
        """
        Estima el período orbital T detectando el primer retorno al perihelio.

        El algoritmo busca el mínimo en la distancia radial r(t) a lo largo
        de la trayectoria. El período se define como el tiempo transcurrido
        entre el instante inicial (perihelio de referencia) y el primer
        mínimo local posterior en r(t).

        Si la trayectoria es demasiado corta para completar una órbita,
        se lanza un aviso y se devuelve np.nan.

        Parameters
        ----------
        Ninguno.

        Returns
        -------
        float
            Período orbital estimado en años. np.nan si no se detecta.
        """
        r = np.linalg.norm(self.posiciones, axis=1)
        # Buscar mínimos locales (cambio de signo de la derivada de r)
        dr = np.diff(r)
        # Un mínimo ocurre donde dr pasa de negativo a positivo
        mins = np.where((dr[:-1] < 0) & (dr[1:] >= 0))[0] + 1

        if len(mins) == 0:
            print(
                f"[Advertencia] No se detectó período para {self.planeta.nombre}. "
                "Considera aumentar n_pasos o el tiempo total de simulación."
            )
            return np.nan

        # El primer mínimo después del inicio es el período
        idx_min = mins[0]
        return self.tiempos[idx_min]

    def semieje_mayor(self) -> float:
        """
        Calcula el semieje mayor 'a' de la órbita elíptica.

        Se obtiene como el promedio de las distancias máxima (afelio) y
        mínima (perihelio) al foco:
            a = (r_max + r_min) / 2

        Parameters
        ----------
        Ninguno.

        Returns
        -------
        float
            Semieje mayor en Unidades Astronómicas (UA).
        """
        r = np.linalg.norm(self.posiciones, axis=1)
        r_min = r.min()
        r_max = r.max()
        return (r_min + r_max) / 2.0
