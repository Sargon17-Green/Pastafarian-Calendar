# Etapa 38 · DISCOVERY19 · ACCEPTED_EXPECTED_RED_RECONSTRUCTED

SHA probado `8cfecc41a9f617542791446fdbea0cf806d5d40a`. [Ejecución 48997055327](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48997055327), intento 1, [trabajo 150704698573](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48997055327/job/150704698573). [Artefacto 16626047166](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48997055327/artifacts/16626047166), 89924 bytes, SHA-256 `a7c71454bc9e5f98e1bd79f8ca670ef48e0073f455dbad9f2aff313a51d4fd62`.

Blob 2cd3ef2ff71149b8c5af5158c40d1c4ff9874c04. Se verificaron los registros de nombres 150704652407, semántica 150704652858 (111/111) y ejecución nativa. ZIP descargado e identidad y resumen SHA-256 cotejados. CRC 30/30, manifiesto 29/29. Se comprobaron las salidas de 10 comandos y la matriz 56+56.

De las 96 consultas, el legado por número de año acertó en seis identidades completas y devolvió 48 ausencias por año distinto. En 42 devolvió una estructura que pertenecía a otro cálculo, otra apertura o un cierre diferente. Las seis secuencias de reemplazo y los estados vacíos coincidieron con el modelo. Se comprobó la clave tras mutar las entradas y el estado de producción se mantuvo en cero.

El hallazgo pertenece a la hipótesis de caché reconstruida. La interfaz pública es de un solo uso y el motor anterior construía la estructura directamente. No se atribuyen a esa interfaz aciertos obsoletos observados solo en la sonda. Continúa PATCH19.

B09 independiente. Sin cambios en main, fusión ni publicación.
