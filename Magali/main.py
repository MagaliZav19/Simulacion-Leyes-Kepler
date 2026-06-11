import numpy as np
from cuerpo_masivo import CuerpoMasivo
from sistema_planetario import SistemaPlanetario


def construir_sistema_solar() -> SistemaPlanetario:
    """
    Construye el sistema solar con cuatro planetas usando parámetros reales.

    Las condiciones iniciales corresponden al perihelio de cada planeta
    (punto de menor distancia al Sol). En el perihelio, la posición es
    [r_perihelio, 0] y la velocidad es perpendicular al eje x: [0, v_perihelio].

    La velocidad en el perihelio se obtiene de la conservación de energía
    y momento angular (vis-viva en perihelio):
        v_perihelio = sqrt(GM * (2/r_per - 1/a))

    donde GM = 4π² UA³/año², r_per = perihelio en UA, a = semieje mayor en UA.

    Parámetros reales (fuente: NASA Planetary Fact Sheet):
    ┌─────────┬──────────┬──────────────┬────────────┐
    │ Planeta │  a (UA)  │  e           │  T (años)  │
    ├─────────┼──────────┼──────────────┼────────────┤
    │ Mercurio│  0.38710 │  0.20563     │  0.24085   │
    │ Venus   │  0.72333 │  0.00677     │  0.61520   │
    │ Tierra  │  1.00000 │  0.01671     │  1.00000   │
    │ Marte   │  1.52366 │  0.09341     │  1.88085   │
    └─────────┴──────────┴──────────────┴────────────┘

    Parameters
    ----------
    Ninguno.

    Returns
    -------
    SistemaPlanetario
        Sistema configurado con los cuatro planetas y sus órbitas calculadas.
    """
    GM = 4.0 * np.pi**2 

    def vel_perihelio(a: float, e: float) -> float:
        """
        Calcula la velocidad orbital en el perihelio.

        Parameters
        ----------
        a : float
            Semieje mayor en UA.
        e : float
            Excentricidad orbital (adimensional).

        Returns
        -------
        float
            Velocidad en el perihelio en UA/año.
        """
        r_per = a * (1 - e)
        return np.sqrt(GM * (2.0 / r_per - 1.0 / a))

    # ── Mercurio ─────────────────────────────────────────────
    a_mer, e_mer = 0.38710, 0.20563
    r_mer = a_mer * (1 - e_mer)
    v_mer = vel_perihelio(a_mer, e_mer)
    mercurio = CuerpoMasivo(
        nombre="Mercurio",
        masa=1.651e-7,           # M_sol
        posicion=[r_mer, 0.0],
        velocidad=[0.0, v_mer],
        color="#b5b5b5",
    )

    # ── Venus ─────────────────────────────────────────────────
    a_ven, e_ven = 0.72333, 0.00677
    r_ven = a_ven * (1 - e_ven)
    v_ven = vel_perihelio(a_ven, e_ven)
    venus = CuerpoMasivo(
        nombre="Venus",
        masa=2.447e-6,
        posicion=[r_ven, 0.0],
        velocidad=[0.0, v_ven],
        color="#e8cda0",
    )

    # ── Tierra ────────────────────────────────────────────────
    a_tie, e_tie = 1.00000, 0.01671
    r_tie = a_tie * (1 - e_tie)
    v_tie = vel_perihelio(a_tie, e_tie)
    tierra = CuerpoMasivo(
        nombre="Tierra",
        masa=3.003e-6,
        posicion=[r_tie, 0.0],
        velocidad=[0.0, v_tie],
        color="#4fc3f7",
    )

    # ── Marte ─────────────────────────────────────────────────
    a_mar, e_mar = 1.52366, 0.09341
    r_mar = a_mar * (1 - e_mar)
    v_mar = vel_perihelio(a_mar, e_mar)
    marte = CuerpoMasivo(
        nombre="Marte",
        masa=3.213e-7,
        posicion=[r_mar, 0.0],
        velocidad=[0.0, v_mar],
        color="#ef5350",
    )

    # ── Construir sistema ─────────────────────────────────────
    sistema = SistemaPlanetario(nombre_estrella="Sol", masa_estrella=1.0)

    print("\n╔══════════════════════════════════════════════════════╗")
    print("║   SIMULACIÓN GRAVITACIONAL — LEYES DE KEPLER         ║")
    print("║   Integrador: Runge-Kutta 4º orden (RK4)             ║")
    print("║   Unidades: UA y años | G·M_☉ = 4π² UA³/año²        ║")
    print("╚══════════════════════════════════════════════════════╝\n")
    print("Integrando órbitas:")


    sistema.agregar_planeta(mercurio, dt=0.0003, n_pasos=2500)
    sistema.agregar_planeta(venus,    dt=0.001,  n_pasos=2000)
    sistema.agregar_planeta(tierra,   dt=0.001,  n_pasos=3000)
    sistema.agregar_planeta(marte,    dt=0.001,  n_pasos=8000)

    return sistema


def main() -> None:
    """
    Función principal del programa.

    Construye el sistema solar, imprime reportes de verificación de Kepler
    para cada planeta y despliega el dashboard gráfico completo.

    Parameters
    ----------
    Ninguno.

    Returns
    -------
    None
    """
    sistema = construir_sistema_solar()
    sistema.imprimir_todos_reportes()

    print("\nGenerando dashboard de visualización...")
    sistema.mostrar_dashboard()
    print("\n¡Simulación completada exitosamente!")


if __name__ == "__main__":
    main()
