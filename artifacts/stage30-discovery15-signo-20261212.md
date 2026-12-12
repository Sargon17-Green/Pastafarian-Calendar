# DISCOVERY15 · representación del signo en WasmKit

El [intento inicial](https://github.com/Sargon17-Green/Pastafarian-Calendar/actions/runs/48993621868/job/150693627092) del SHA 26e591e09a9ea398f718f042c44d12217b0486e7 falló en el comparador tras compilar y validar ambos módulos. Nombres 150693594801 y semántica 150693595119 correctos. ZIP 16624304819 descargado, 83520 bytes, SHA-256 3281e04555f84eb8708208c76147451a44558263302b34b9b44f43f6f5b86c40. CRC 19/19 y manifiesto 18/18. Identidad y fuentes comprobadas.

puerta_00 salió con código 0 y sin errores de ejecución. Solo difieren las posiciones 0, 3 y 13 del vector de 16 valores. En los tres signos negativos se leyó 4294967295, patrón de −1 en la salida i32 de WasmKit. Intervalo 345 correcto. No se ejecutaron los otros 25 casos. La etapa sigue sin aceptar.

La comparación ahora codifica exclusivamente la palabra de signo como entero de 32 bits sin signo. Se verificó la corrección con el vector completo del primer ZIP y la igualdad exacta de la sonda generada, el DUT y la matriz original. La siguiente ejecución comprueba los 26 recorridos en el SHA corregido y conserva la misma puerta.
