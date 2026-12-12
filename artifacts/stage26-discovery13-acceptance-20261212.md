# Etapa 26 · DISCOVERY13 · ACCEPTED_EXPECTED_RED_DUT

SHA probado `75522c0ad0e9b53cb4aedff7e36f8c63cc82955d`. [Ejecución 48992096350](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48992096350), intento 1, [trabajo 150688816168](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48992096350/job/150688816168). [Artefacto 16624132708](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48992096350/artifacts/16624132708), 142223 bytes, SHA-256 `475854a0b443282e42b19821e652478197aec654eb5268e2d22d07fe5438cbe4`.

Se acepta el diagnóstico con fallo real del DUT. El blob 5bcc7dd43df88e700adaa71ac14f278109f13506 conserva dos trampas de producción reproducibles. Los trabajos de nombres 150688772046, semántica 150688772409 (111/111) y sonda terminaron correctamente porque el diagnóstico exigía detectar ambas. Se cotejaron los registros, el ZIP descargado y el digest. CRC 182/182, manifiesto 181/181, identidad y matriz 56+56. Se retiró la sonda con igualdad de bytes.

Los 83 comandos ordinarios terminaron con salida 0 y stderr vacío. La matriz de 156 casos tuvo 58 rechazos iniciales y el módulo reconstruido dio 47 divergencias y 109 coincidencias. La ruta de celdas amplias $s_choose_short coincide en los 156 casos. En las dos rutas de celdas pequeñas se verificó también la pérdida del límite al pasar de M a 1 en sentido positivo.

Por separado, con M=2^127−1, N=922, primera respuesta M y paso −1, los dos procesos devolvieron 1 con Trap: unreachable. Las trazas 22 ← 103 ← 104 ← 206 y 22 ← 103 ← 111 ← 207 corresponden a $sub, $ring_step_residue, $choose_922 o $choose_small_n y su respectiva exportación. El testigo confirmó TMP5=M y TMP6=M−221 antes de crear la unidad. Después TMP5=0, TMP6=1 y TMP7=1. $r_from_u64 ejecuta $save_big y $divmod usa TMP5 y TMP6. Se intenta restar 1 de 0. Es un defecto del rechazo aplicado en producción, adicional a la hipótesis reconstruida de acceso directo. La etapa 27 deberá conservar candidato y límite, probar ambos sentidos y demostrar que la operación de legado se invoca solo tras aceptar el valor.

B09 independiente. Sin cambios en main, fusión ni publicación.
