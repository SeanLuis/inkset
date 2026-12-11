# Sietedientes

Propuesta de identidad para un taller ficticio de cajas de música de manivela. El nombre sale de una pieza que normalmente queda escondida bajo la tapa, el peine de acero. En el símbolo, sus siete dientes forman el ala de un pájaro. Al girar la manivela, el pájaro de la tapa parece a punto de cantar.

![Caja de Sietedientes con el pájaro en latón y ficha de la melodía Alba](application.png)

**Alba** es la primera melodía propuesta para la colección. La ficha se lee de izquierda a derecha. Cada punto grande indica una nota y cada columna, un pulso. La ficha y el audio se generan con la misma secuencia de siete notas. [Escuchar la maqueta sintetizada](alba.wav) · [Ver la ficha plana](tune-card.svg)

## Construcción

![Retícula con la diagonal de las siete puntas, los centros de los arcos y las cotas del peine](construction.png)

El módulo **u** es la luz entre dientes. Con el origen en la esquina superior izquierda, la caja de tinta mide 41 × 26 u. El primer diente empieza en y = 6 u. Cada diente mide 2 u de grueso y el siguiente empieza 3 u más abajo. Sus extremos caen en la recta x = y − 6. Las seis ranuras llegan al eje x = 24 u y cierran con un semicírculo de radio 0,5 u. El centro de la cabeza es (29, 6), el del pecho es (21, 12) y el del ojo es (30, 4). El ojo y los huecos dejan pasar el color del soporte. [Retícula vectorial](construction.svg) · [Modelo geométrico](geometry.py)

## Elecciones de dibujo

| Prueba | Observación y decisión |
| --- | --- |
| Nota, manivela o peine | A igual altura, la nota podía identificar cualquier actividad musical. La manivela sola parecía una herramienta. Con el peine se ve primero el pájaro y después se pueden contar los dientes que le dan nombre. [Tres bocetos a una tinta](routes.svg) |
| Nombre sobre la tapa | Probé Archivo, Zilla Slab y Fraunces. Las curvas de la S y el ritmo de las cuatro e de Fraunces acompañan la cabeza redonda. Ajusté el espaciado y redibujé los dos puntos de las íes como círculos, el mismo gesto que el ojo. [Nombre trazado](masters/name.svg) |
| Maestro y reducción | En el dibujo de 26 px cada ranura ocupa 1 px. En la versión para 16 px, tanto el diente como la ranura ocupan 1 px. Amplié el ojo tras la primera prueba y volví a contar siete bandas de tinta separadas por seis huecos en el PNG a 1×. [Prueba de reducción](reduction.png) |
| Uso en claro sobre oscuro | La luz de cada ranura crece 0,12 u por lado para compensar el peso visual del ala clara. La prueba compara ambas versiones sobre su fondo de uso. [Símbolo claro](masters/bird-reversed.svg) |

## Uso

| Pieza | Archivo y medida |
| --- | --- |
| Firma con nombre | [Firma horizontal](masters/signature.svg) o [firma clara](masters/signature-reversed.svg), desde 32 px de altura total. El nombre mide 15 u de alto, está centrado sobre la altura de 26 u y empieza a 7 u del pico. |
| Sello en papel claro | [Símbolo en tinta ciruela](masters/bird.svg) o [a una tinta](masters/bird-black.svg), desde 26 px de alto. Dejar libres 7 u desde la tinta en cada lado, con un mínimo de 3 u en una etiqueta estrecha. |
| Sello pequeño | [Maestro de reducción](masters/bird-micro.svg), de 16 a 25 px de alto. A 16 px su caja mide 26 × 16 px. |
| Tapa y ficha | Ciruela **#521D34**, papel **#FBF0DB** y latón **#DFC287**. El dorado de la tapa es una simulación digital. La estampación y su tamaño mínimo físico requieren una muestra sobre el material. [Aplicación editable](application.svg) |

**Fuentes de trabajo.** En una caja histórica documentada por Museums Victoria, las púas de un cilindro de latón hacen vibrar los dientes de un peine afinado. Esa relación entre forma y sonido dio origen al ala. Para comprobar la versión clara usé como referencia la corrección óptica que IBM documenta para sus bandas. [Pieza de Museums Victoria](https://collections.museumsvictoria.com.au/items/404996) · [IBM Design Language](https://www.ibm.com/design/language/ibm-logos/8-bar/)

El nombre parte de Fraunces v1.000, con licencia SIL Open Font License 1.1. El dibujo usa peso 585, tamaño óptico 70, suavidad 35 y WONK 1. Ajuste de espaciado de −12/1000 em. La geometría del nombre se conserva en [name.json](name.json). [Familia y licencia](https://github.com/google/fonts/tree/main/ofl/fraunces)

El verificador de Inkset terminó sin errores en los 11 SVG. Conserva avisos sobre curvas y solapes en los contornos de la tipografía, detalles menores de un píxel en las reducciones y los colores de la maqueta. La contraforma del ojo permanece abierta a 16 px en el dibujo pequeño.

Para regenerar los maestros, las láminas SVG, el inventario y la melodía, ejecutar `python3 generate.py` desde esta carpeta. [Generador](generate.py) · [Inventario de archivos](brand.json)
