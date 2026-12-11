# HANDOFF

Nombre propuesto para una marca deportiva de atletismo de relevos. En inglés, *handoff* es la entrega del testigo. Esta primera revisión presenta el símbolo a una tinta.

![Símbolo negro a la izquierda y construcción geométrica a la derecha, con pruebas de reducción](symbol-study.png)

La idea parte del instante en que una mano suelta el testigo y la siguiente lo recibe. Dos piezas abiertas se enfrentan, con un relevo de altura entre ellas. El blanco central queda abierto por ambos extremos. De Nike tomé una pregunta concreta del encargo a Carolyn Davidson: ¿cuánto movimiento puede sugerir una sola silueta vista de lado? [Historia del Swoosh, Nike](https://about.nike.com/en/magazine/nike-swoosh-logo-history)

## Cómo reconstruirlo

1. Con el eje y hacia abajo, situar A en (0, 0). Dibujar dos semicircunferencias concéntricas a la izquierda de A, con radios de 11 y 5 u. La banda mide 6 u.
2. Desde la tangente superior exterior extender el brazo hasta x = 15 u. En la tangente inferior interior, hasta x = 8 u. Cortar ambos extremos a 45° respecto de las tangentes. Los vértices restantes quedan en (9, −5) y (2, 11).
3. Copiar la pieza con un giro de 180° alrededor de (13, −4). Su centro B queda en (26, −8). Inclinar el conjunto hacia arriba y a la derecha con una pendiente de 1:3, equivalente a 18,435°.

El maestro contiene un único trazado con dos contornos cerrados. La lámina reutiliza ese trazado para que al ocultar las guías coincidan el contorno técnico y la silueta. [Maestro transparente](masters/handoff.svg) · [Retícula vectorial](symbol-study.svg) · [Modelo](generate.py)

## Elección y prueba

Las bandas diagonales del primer boceto expresaban velocidad, pero servían para cualquier disciplina. Los dos corchetes del segundo delimitaban la zona de cambio y dejaban la figura estática. La propuesta elegida conserva las dos posiciones y desplaza una respecto de la otra. Al aislarla también puede recordar un eslabón abierto. [Comparación a igual altura](routes.svg)

En las pruebas de pantalla a 16, 24 y 32 px de altura, las dos masas permanecen separadas. El mínimo propuesto es 16 px. El verificador detecta espesores subpíxel en los vértices de los cortes; el mínimo se ha juzgado por la separación visible de las piezas. La reproducción física queda pendiente.

Para regenerar los tres SVG y el inventario, ejecutar `python3 generate.py` desde esta carpeta.
