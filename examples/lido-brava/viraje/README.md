# Viraje

![Cartel azul de Viraje con dos trayectorias de vuelta. Calle 04, nado libre de 07:30 a 09:00.](lane-board.png)

Propuesta de nombre e identidad para la piscina municipal de mar del caso [Lido Brava](../project-sheet.md). En el paseo se necesita reconocer la piscina. Al borde del vaso interesa otra cosa, saber en qué calle entrar y por dónde se vuelve.

## Del nombre al cartel

*Lido Brava* evocaba la costa y su escalera señalaba el acceso al agua. Probamos *Calle Cuatro* para acercar el nombre a la señalización, pero en la calle tres habría dos números distintos en el mismo cartel. **Viraje** nombra el giro que hace el nadador al tocar la pared. Se puede pronunciar por megafonía y funciona en cualquiera de las calles.

El nadador de perfil identificaba el deporte. La T pintada en el fondo indicaba dónde termina la calle, aunque aislada parecía una letra. En el dibujo elegido, dos recorridos giran alrededor del mismo punto. El brazo que vuelve es más largo. Las flechas se añaden al diagrama del cartel para indicar el sentido de circulación. [Comparación de los tres dibujos](routes.svg)

## Aplicación

| Uso | Arte y regla |
| --- | --- |
| Entrada o primer contacto | Usar la [firma azul](masters/viraje-lockup.svg) sobre azulejo claro o la [firma clara](masters/viraje-lockup-reversed.svg) sobre azul. Altura mínima propuesta de 24 px. Dejar al menos el grosor de una pista entre el borde de la tinta y otro elemento. |
| Calle ya identificada | El [símbolo](masters/viraje-symbol.svg) admite 16 px de alto. Los dos retornos deben quedar abiertos. |
| Cartel de sesión | Editar el número, la actividad y el horario en el [cartel vectorial](lane-board.svg). El número permite elegir calle desde lejos. La franja inferior reúne los datos que se leen al acercarse. |
| Una tinta | Usar la [firma negra](masters/viraje-lockup-one-color.svg). La dirección de nado se expresa con flechas y se puede leer en escala de grises. |

El [generador](generate.py) parte de dos radios de 36 y 18 unidades y de una pista de 10. En la firma clara la pista pierde 0,7 unidades. El nombre parte de Archivo 800 v2.001, con espaciado de −28/1000 em e inclinación de 0,21. Los seis caracteres están trazados en [la matriz del nombre](name.json). [Archivo, SIL Open Font License](https://github.com/Omnibus-Type/Archivo)

Para regenerar los SVG y el [inventario](brand.json), ejecutar `python3 generate.py` desde esta carpeta. En la [prueba de reducción](reduction.png) se ven los dos giros separados a 16 px. El verificador señala estrechamientos en algunas uniones de la tipografía a escala pequeña. La distancia de lectura en el paseo y los reflejos sobre el cartel requieren una muestra instalada.
