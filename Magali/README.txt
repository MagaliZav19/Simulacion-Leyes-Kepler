
	PREGUNTA 2: Gráfica T² vs a³: ¿es lineal?, ¿Cuál es la pendiente esperada?
¿Es lineal? Si, demuestra visualmente la Tercera ley. El periodo (T²) se grafica en el eje Y, y contra el semieje (a³) en el eje X, así que todos se alinean sobre una línea recta.
¿Cuál es la pendiente? En el código, la velocidad de la Tierra se estableció em 6.39. Usando UA (Unidades Astronómicas) para la distancia y AÑOS para el tiempo. Por lo tanto, la pendiente de la recta de 1 (años²/UA³).

	PREGUNTA 3: Grafica de  ́area barrida vs. tiempo: ¿se mantiene constante?, ¿Qué error numérico introduce el integrador RK4?
¿Se mantiene constante? Físicamente si. La Segunda ley de Kepler dictamina que la velocidad areal es una constante del movimiento, que esta ligada a la conservación angular. Si se grafica como area acomodada vs tiempo, se vera una línea recta.
¿Error numérico de RK4? Range-Kutta de 4to orden, es bueno como integrador, pero no como simplectico. Significa, que no se conserva la energia exacta (como la energia total o el momento angular). El integrador introduce el error: "error de truncamiento global".

	PREGUNTA 4:¿Qué ocurre con la orbita si perturbes ligeramente la velocidad inicial en un 1 %?, ¿Sigue siendo una elipse? Explica física y numéricamente.
¿Que ocurre en la Tierra? Al aumentar la velocidad inicial de la Tierra 1%, se incrementa su energia cinetica. La oprbita se vuelve mas grande y el punto de inyeccion mas cercano al Sol, se alejara del planeta.
¿Sigue siendo una elipse? Si. Para que un cuerpo deje de moverse (como en una elipse) y escape del sistema, la energia mecanica total (E) debe ser mayor o igual a cero. Al aumentar 1% la energia se mantiene en el lado negativo (E<0). 
-Numericamente: El RK4 solo toma nuevas condiciones iniciales, y al resolver las ecuaciones diferenciales los algoritmos diseñan una trayectoria cerrada (con curvaturas muy grandes). Numericamente, la orbita esta cerrada en si misma durnate mucho tiempo y estable.