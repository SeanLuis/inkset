# Banco Vadal

![Etiqueta de Banco Vadal atada a una caja. Identifica la ostra de fondo, el banco Punta Leste y el lote 018. El talón desprendible indica 24 ostras.](harvest-ticket.png)

Propuesta de nombre e identidad para la cooperativa del caso [Ostra](../project-sheet.md). La etiqueta acompaña una caja desde la ría hasta la cocina. Cuando se desprende el talón, ambas partes deben seguir refiriéndose a la misma cosecha.

## Del nombre a la etiqueta

*Ostra* identifica la especie. *Bajamar* sitúa la actividad en la costa, aunque cabría en la puerta de casi cualquier restaurante de mar. **Banco Vadal** une el banco ostrícola con la ría ficticia del encargo. *Vadal* se compone en cursiva, como el topónimo de una carta náutica. La especie tiene su propia línea y el nombre del banco de origen puede cambiar de un lote al siguiente.

Una concha abierta con perla se acercaba a la joyería. Un registro rectangular dejaba sitio para anotar el lote, pero perdía toda referencia al producto. La etiqueta recoge la función de ese registro y lleva una valva cerrada con un umbo desplazado y capas de crecimiento desiguales. La composición deja sitio para el nombre y para el dato que debe sobrevivir al desgarro. [Comparación de los tres dibujos](routes.svg)

## Aplicación

| Uso | Arte y regla |
| --- | --- |
| Caja | Editar la [etiqueta desplegada](ticket-artwork.svg). Repetir el número de lote en cuerpo y talón. La línea discontinua señala la separación. La [vista sobre la caja](harvest-ticket.svg) muestra la colocación. |
| Etiqueta grande | Usar la [valva grabada](masters/banco-vadal-engraving.svg) desde 128 px de alto. Las incisiones dejan ver el papel. |
| Sello de una tinta | Usar la [valva reducida](masters/banco-vadal-stamp.svg) desde 32 px de alto. Conserva dos cortes interiores anchos. Reservar alrededor al menos un cuarto de su altura. |
| Firma de la cooperativa | Usar la [firma verde](masters/banco-vadal-lockup.svg) sobre papel claro y la [firma clara](masters/banco-vadal-lockup-reversed.svg) sobre verde. Altura mínima propuesta de 32 px. |

El [generador](generate.py) dibuja el grabado y el sello a partir de un contorno común. El nombre combina Alegreya Regular e Italic v2.009, con ajuste de −16/1000 em y una separación adicional de 230/1000 em entre palabras. Su [matriz trazada](name.json) conserva el dibujo sin depender de fuentes instaladas. [Alegreya, SIL Open Font License](https://github.com/huertatipografica/Alegreya)

Para regenerar los SVG y el [inventario](brand.json), ejecutar `python3 generate.py` desde esta carpeta. La [prueba de reducción](reduction.png) muestra los dos cortes del sello a 32 px. El verificador señala puntas por debajo de un píxel en las estrías del grabado grande, de ahí la versión específica para sellar. La absorción de tinta y la resistencia del talón en una caja húmeda quedan pendientes de prueba física.
