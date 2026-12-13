"""Instrumentación de la auditoría. Revertir cada inserción debe restituir el WAT exacto."""
import stage55_auditoria as a

def preparar(original):
    inserciones=[]
    def antes(marca,texto):
        nonlocal fuente
        assert fuente.count(marca)==1 and texto not in fuente
        fuente=fuente.replace(marca,texto+marca,1)
        inserciones.append((marca,texto))

    fuente=original
    antes('  (func $reservarPaso ','''  (global $qaNivel (export "nivel") (mut i32) (i32.const -1))
  (global $qaPendientes (export "pendientes") (mut i32) (i32.const 0))
  (global $qaDano (export "dano") (mut i32) (i32.const 0))
  (global $qaContar (export "contar") (mut i32) (i32.const 0))
  (global $qaConfirmaciones (export "confirmaciones") (mut i32) (i32.const 0))
  (global $qaCaliente (export "caliente") (mut i32) (i32.const 0))
  (global $qaRepetir (mut i32) (i32.const 0))
  (func $qaComparar (param $a i32) (param $b i32) (param $n i32)
    (if (global.get $qaRepetir)
      (then (call $comprobarVector (local.get $a) (local.get $b) (local.get $n)))
      (else (memory.copy (local.get $b) (local.get $a) (local.get $n)))))
''')
    antes('    (local.set $p (i32.add (i32.const 34096)', '''    ;; Inyección antes de la reserva. Comparar la entrada completa de la fase al reintentar.
    (if (i32.and (i32.eq (local.get $nivel) (global.get $qaNivel))
                 (i32.eq (local.get $fase) (select (i32.const 17) (i32.const 20) (local.get $nivel)))) (then
      (if (i32.or (global.get $qaRepetir) (global.get $qaPendientes)) (then
        (call $qaComparar (i32.const 0) (i32.const 47000000) (i32.const 34000))
        (call $qaComparar (i32.const 34000) (i32.const 47034000) (i32.const 32))
        (call $qaComparar (i32.const 48000000) (i32.const 47035000)
          (i32.sub (global.get $W_HEAP) (i32.const 48000000)))
        (if (global.get $qaPendientes) (then
          (global.set $qaRepetir (i32.const 1))
          (global.set $qaPendientes (i32.sub (global.get $qaPendientes) (i32.const 1)))
          (return (i32.const 0))))
        (global.set $qaRepetir (i32.const 0))))))
''')
    antes('    (i32.store (global.get $ctx) (local.get $cDay))', '''    (if (global.get $qaContar) (then
      (i32.store (i32.const 34032) (i32.const 100))
      (i32.store (i32.const 34036) (i32.const 4600))
      (i32.store (i32.const 34084) (i32.const 1200))
      (i32.store (i32.const 34060) (i32.const -20))))
''')
    antes('    (if (call $cmp (local.get $p) (i32.const 34752))', '''    (if (i32.eq (global.get $qaDano) (i32.const 1)) (then (i32.store (i32.const 34752) (i32.const 0))))
''')
    antes('          (if (i32.eqz (call $s_validate_structure (local.get $entrada)))', '''          (if (i32.eq (global.get $qaDano) (i32.const 2)) (then (i32.store (global.get $s_LENGTHS) (i32.const 0))))
''')
    antes('          (call $cachePutWithGuard (local.get $year) (local.get $cDay) (local.get $entrada)))', '''          (global.set $qaConfirmaciones (i32.add (global.get $qaConfirmaciones) (i32.const 1)))
''')
    antes('          (local.set $pc (i32.const 80))', '''          (global.set $qaCaliente (i32.add (global.get $qaCaliente) (i32.const 1)))
''')
    vuelta=fuente
    for marca,texto in reversed(inserciones):
        assert vuelta.count(texto+marca)==1
        vuelta=vuelta.replace(texto+marca,marca,1)
    assert vuelta==original
    return a.q.overlay(fuente,['''  (export "registro" (global $anotar))
  (export "residente" (global $legacyCacheValue))
  (func (export "interna") (param $c i64) (param $t i64) (result i32)
    (call $calendarDateSpaghetti (call $w_from_i64 (local.get $c)) (call $w_from_i64 (local.get $t))))'''])
