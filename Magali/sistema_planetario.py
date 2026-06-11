"""
Módulo: sistema_planetario.py
Contiene la clase SistemaPlanetario, que gestiona múltiples planetas,
coordina la integración de sus órbitas y genera todas las visualizaciones.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import Ellipse

from cuerpo_masivo import CuerpoMasivo
from orbita import Orbita
from analizador_kepler import AnalizadorKepler


class SistemaPlanetario:
    """
    Gestiona un conjunto de planetas orbitando una estrella central,
    calcula sus trayectorias y genera visualizaciones completas de las
    tres leyes de Kepler.

    Attributes
    ----------
    nombre_estrella : str
        Nombre de la estrella central (e.g., 'Sol').
    masa_estrella : float
        Masa de la estrella en M_sol.
    planetas : list[CuerpoMasivo]
        Lista de planetas en el sistema.
    orbitas : list[Orbita]
        Lista de órbitas calculadas (una por planeta).
    analizadores : list[AnalizadorKepler]
        Lista de analizadores Kepler (uno por planeta).
    """

    def __init__(self, nombre_estrella: str = "Sol", masa_estrella: float = 1.0):
        """
        Inicializa el sistema planetario con una estrella central.

        Parameters
        ----------
        nombre_estrella : str, optional
            Nombre de la estrella. Default: 'Sol'.
        masa_estrella : float, optional
            Masa de la estrella en unidades de M_sol. Default: 1.0.

        Returns
        -------
        None
        """
        self.nombre_estrella = nombre_estrella
        self.masa_estrella = masa_estrella
        self.planetas: list[CuerpoMasivo] = []
        self.orbitas: list[Orbita] = []
        self.analizadores: list[AnalizadorKepler] = []

    def agregar_planeta(
        self,
        planeta: CuerpoMasivo,
        dt: float = 0.001,
        n_pasos: int = 15000,
    ) -> None:
        """
        Agrega un planeta al sistema, integra su órbita y crea su analizador.

        Parameters
        ----------
        planeta : CuerpoMasivo
            Objeto planeta con condiciones iniciales definidas.
        dt : float, optional
            Paso de tiempo de integración en años. Default: 0.001.
        n_pasos : int, optional
            Número de pasos de integración. Default: 15000.

        Returns
        -------
        None
        """
        print(f"  Integrando órbita de {planeta.nombre}...", end="", flush=True)
        orbita = Orbita(planeta, masa_central=self.masa_estrella, dt=dt, n_pasos=n_pasos)
        analizador = AnalizadorKepler(orbita)
        self.planetas.append(planeta)
        self.orbitas.append(orbita)
        self.analizadores.append(analizador)
        print(f" listo. T={analizador.T:.3f} a, a={analizador.a:.3f} UA")

    def imprimir_todos_reportes(self) -> None:
        """
        Imprime el reporte de verificación de Kepler para todos los planetas.

        Parameters
        ----------
        Ninguno.

        Returns
        -------
        None
        """
        print("\n" + "=" * 55)
        print("  VERIFICACIÓN NUMÉRICA — TERCERA LEY DE KEPLER")
        print("  (Unidades: UA y años | valor esperado T²/a³ = 1)")
        print("=" * 55)
        for an in self.analizadores:
            an.imprimir_reporte()

    def graficar_orbitas(self, ax: plt.Axes = None) -> plt.Axes:
        """
        Dibuja las órbitas de todos los planetas en el plano xy (UA).

        La estrella central se marca en el origen. Cada órbita se dibuja
        con su color característico y se etiqueta con el nombre del planeta.

        Parameters
        ----------
        ax : plt.Axes, optional
            Ejes matplotlib donde graficar. Si es None, se crea una figura nueva.

        Returns
        -------
        plt.Axes
            El objeto Axes con la gráfica generada.
        """
        if ax is None:
            fig, ax = plt.subplots(figsize=(8, 8))

        ax.set_facecolor("#0d0d1a")
        ax.scatter(0, 0, color="yellow", s=200, zorder=5, label=self.nombre_estrella,
                   edgecolors="orange", linewidths=1.5)

        for orbita in self.orbitas:
            pos = orbita.posiciones
            ax.plot(pos[:, 0], pos[:, 1],
                    color=orbita.planeta.color,
                    linewidth=1.2,
                    label=orbita.planeta.nombre,
                    alpha=0.85)
            # Marcar posición inicial
            ax.scatter(pos[0, 0], pos[0, 1],
                       color=orbita.planeta.color, s=40, zorder=4)

        ax.set_xlabel("x [UA]", color="white")
        ax.set_ylabel("y [UA]", color="white")
        ax.set_title("Órbitas del Sistema Solar (plano xy)", color="white", fontsize=13)
        ax.legend(loc="upper right", facecolor="#1a1a2e", labelcolor="white", fontsize=9)
        ax.set_aspect("equal")
        ax.tick_params(colors="white")
        ax.spines[:].set_color("#333355")
        ax.grid(True, color="#222244", linewidth=0.5, linestyle="--")
        return ax

    def graficar_tercera_ley(self, ax: plt.Axes = None) -> plt.Axes:
        """
        Grafica T² vs a³ para verificar la linealidad de la tercera ley.

        La tercera ley de Kepler predice T² = a³ (en UA y años), por lo que
        la gráfica debe mostrar puntos sobre la recta y = x con pendiente 1.

        Parameters
        ----------
        ax : plt.Axes, optional
            Ejes donde graficar. Si es None, se crea figura nueva.

        Returns
        -------
        plt.Axes
            Axes con la gráfica de T² vs a³.
        """
        if ax is None:
            fig, ax = plt.subplots(figsize=(7, 6))

        a3_vals = []
        T2_vals = []
        colores = []
        nombres = []

        for an in self.analizadores:
            res = an.verificar_tercera_ley()
            if not np.isnan(res["T"]):
                a3_vals.append(res["a"] ** 3)
                T2_vals.append(res["T"] ** 2)
                colores.append(an.orbita.planeta.color)
                nombres.append(res["planeta"])

        a3_arr = np.array(a3_vals)
        T2_arr = np.array(T2_vals)

        # Línea teórica T² = a³ (pendiente = 1 en estas unidades)
        a3_line = np.linspace(0, max(a3_arr) * 1.1, 200)
        ax.plot(a3_line, a3_line, "w--", linewidth=1.5,
                label="Teoría: T² = a³  (pendiente = 1)", alpha=0.7)

        for i, (x, y, c, n) in enumerate(zip(a3_arr, T2_arr, colores, nombres)):
            ax.scatter(x, y, color=c, s=100, zorder=5, edgecolors="white", linewidths=0.8)
            ax.annotate(n, (x, y), textcoords="offset points",
                        xytext=(8, 5), color=c, fontsize=9)

        ax.set_facecolor("#0d0d1a")
        ax.set_xlabel("a³  [UA³]", color="white")
        ax.set_ylabel("T²  [años²]", color="white")
        ax.set_title("Tercera Ley de Kepler: T² vs a³", color="white", fontsize=13)
        ax.legend(facecolor="#1a1a2e", labelcolor="white", fontsize=9)
        ax.tick_params(colors="white")
        ax.spines[:].set_color("#333355")
        ax.grid(True, color="#222244", linewidth=0.5, linestyle="--")
        return ax

    def graficar_area_barrida(self, ax: plt.Axes = None, n_intervalos: int = 50) -> plt.Axes:
        """
        Grafica el área barrida por el vector de posición vs tiempo para
        verificar la segunda ley de Kepler (área constante).

        Parameters
        ----------
        ax : plt.Axes, optional
            Ejes donde graficar. Si es None, se crea figura nueva.
        n_intervalos : int, optional
            Número de segmentos temporales para calcular el área. Default: 50.

        Returns
        -------
        plt.Axes
            Axes con la gráfica de área barrida vs tiempo.
        """
        if ax is None:
            fig, ax = plt.subplots(figsize=(9, 5))

        ax.set_facecolor("#0d0d1a")

        for an in self.analizadores:
            t_c, areas = an.area_barrida(n_intervalos=n_intervalos)
            # Normalizar áreas respecto al valor medio para comparar en una sola escala
            area_media = np.mean(areas)
            coef_var = np.std(areas) / area_media * 100
            ax.plot(t_c, areas,
                    color=an.orbita.planeta.color,
                    linewidth=1.5,
                    label=f"{an.orbita.planeta.nombre}  (CV={coef_var:.3f}%)")
            ax.axhline(area_media,
                       color=an.orbita.planeta.color,
                       linewidth=0.8, linestyle=":",
                       alpha=0.6)

        ax.set_xlabel("Tiempo [años]", color="white")
        ax.set_ylabel("Área barrida por intervalo [UA²]", color="white")
        ax.set_title("2ª Ley de Kepler: Área Barrida vs Tiempo", color="white", fontsize=13)
        ax.legend(facecolor="#1a1a2e", labelcolor="white", fontsize=8, loc="right")
        ax.tick_params(colors="white")
        ax.spines[:].set_color("#333355")
        ax.grid(True, color="#222244", linewidth=0.5, linestyle="--")
        return ax

    def graficar_perturbacion(
        self,
        planeta: CuerpoMasivo,
        porcentaje_perturbacion: float = 0.01,
        dt: float = 0.001,
        n_pasos: int = 15000,
        ax: plt.Axes = None,
    ) -> plt.Axes:
        """
        Simula la órbita original de un planeta y una versión perturbada en un 1%
        de la velocidad inicial, graficando ambas para comparar.

        La perturbación consiste en aumentar el módulo del vector de velocidad
        inicial en un factor (1 + porcentaje_perturbacion), manteniendo su dirección.

        Parameters
        ----------
        planeta : CuerpoMasivo
            El planeta cuya órbita se va a perturbar.
        porcentaje_perturbacion : float, optional
            Fracción de la velocidad inicial que se añade como perturbación.
            Default: 0.01 (1%).
        dt : float, optional
            Paso de tiempo en años. Default: 0.001.
        n_pasos : int, optional
            Número de pasos. Default: 15000.
        ax : plt.Axes, optional
            Ejes donde graficar. Si es None, se crea figura nueva.

        Returns
        -------
        plt.Axes
            Axes con la comparación de órbitas original vs perturbada.
        """
        if ax is None:
            fig, ax = plt.subplots(figsize=(8, 8))

        # Órbita original
        orbita_orig = Orbita(planeta, masa_central=self.masa_estrella, dt=dt, n_pasos=n_pasos)

        # Planeta perturbado: misma posición, velocidad escalada en (1 + δ)
        vel_perturbada = planeta.velocidad * (1 + porcentaje_perturbacion)
        planeta_pert = CuerpoMasivo(
            nombre=f"{planeta.nombre} (+{porcentaje_perturbacion*100:.0f}%v)",
            masa=planeta.masa,
            posicion=planeta.posicion.copy(),
            velocidad=vel_perturbada,
            color="#ff6b6b",
        )
        orbita_pert = Orbita(planeta_pert, masa_central=self.masa_estrella, dt=dt, n_pasos=n_pasos)

        ax.set_facecolor("#0d0d1a")
        ax.scatter(0, 0, color="yellow", s=200, zorder=5,
                   edgecolors="orange", linewidths=1.5, label=self.nombre_estrella)

        pos_o = orbita_orig.posiciones
        pos_p = orbita_pert.posiciones
        ax.plot(pos_o[:, 0], pos_o[:, 1], color=planeta.color, linewidth=1.5,
                label=f"{planeta.nombre} (original)", alpha=0.9)
        ax.plot(pos_p[:, 0], pos_p[:, 1], color="#ff6b6b", linewidth=1.5,
                linestyle="--", label=f"{planeta.nombre} (perturbado +1% v)", alpha=0.9)

        # Calcular excentricidad para ambas órbitas
        r_o = np.linalg.norm(pos_o, axis=1)
        a_o = (r_o.min() + r_o.max()) / 2
        e_o = (r_o.max() - r_o.min()) / (r_o.max() + r_o.min())

        r_p = np.linalg.norm(pos_p, axis=1)
        a_p = (r_p.min() + r_p.max()) / 2
        e_p = (r_p.max() - r_p.min()) / (r_p.max() + r_p.min())

        info = (
            f"Original:   a={a_o:.3f} UA, e={e_o:.4f}\n"
            f"Perturbada: a={a_p:.3f} UA, e={e_p:.4f}"
        )
        ax.text(0.03, 0.03, info, transform=ax.transAxes,
                color="white", fontsize=9, verticalalignment="bottom",
                bbox=dict(boxstyle="round", facecolor="#1a1a2e", alpha=0.8))

        ax.set_xlabel("x [UA]", color="white")
        ax.set_ylabel("y [UA]", color="white")
        ax.set_title(
            f"Efecto de perturbación del +1% en velocidad — {planeta.nombre}",
            color="white", fontsize=12
        )
        ax.legend(facecolor="#1a1a2e", labelcolor="white", fontsize=9)
        ax.set_aspect("equal")
        ax.tick_params(colors="white")
        ax.spines[:].set_color("#333355")
        ax.grid(True, color="#222244", linewidth=0.5, linestyle="--")
        return ax

    def mostrar_dashboard(self) -> None:
        """
        Genera y muestra un dashboard de cuatro gráficas con:
            1. Órbitas planetarias en el plano xy.
            2. Tercera ley de Kepler (T² vs a³).
            3. Área barrida vs tiempo (segunda ley).
            4. Comparación de órbita original vs perturbada (Tierra).

        Parameters
        ----------
        Ninguno.

        Returns
        -------
        None
            Abre ventana interactiva de matplotlib con el dashboard completo.
        """
        plt.style.use("dark_background")
        fig = plt.figure(figsize=(16, 12), facecolor="#0a0a1a")
        fig.suptitle(
            "Simulación Gravitacional — Verificación Numérica de las Leyes de Kepler\n"
            "Unidades: UA y años  |  G·M_☉ = 4π² UA³/año²",
            color="white", fontsize=14, fontweight="bold", y=0.98,
        )

        gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.38, wspace=0.32)
        ax1 = fig.add_subplot(gs[0, 0])
        ax2 = fig.add_subplot(gs[0, 1])
        ax3 = fig.add_subplot(gs[1, 0])
        ax4 = fig.add_subplot(gs[1, 1])

        self.graficar_orbitas(ax=ax1)
        self.graficar_tercera_ley(ax=ax2)
        self.graficar_area_barrida(ax=ax3, n_intervalos=60)

        # Perturbación aplicada al primer planeta (más rápido de simular)
        tierra = self.planetas[2]  # índice 2 = Tierra
        self.graficar_perturbacion(
            planeta=tierra, porcentaje_perturbacion=0.01,
            dt=0.001, n_pasos=15000, ax=ax4
        )

        plt.savefig("kepler_dashboard.png", dpi=130, bbox_inches="tight",
                    facecolor="#0a0a1a")
        print("\n  Dashboard guardado como 'kepler_dashboard.png'")
        plt.show()
