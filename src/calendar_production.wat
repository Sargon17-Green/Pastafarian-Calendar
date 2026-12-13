(module
  ;; Motor de calendario de producción separado; integración inicial acotada.
  ;; El arranque y el oráculo histórico permanecen inalterados.
  (memory (export "memory") 1024 12288)

  (global $BASE i64 (i64.const 1073741824))

  (global $MASK i64 (i64.const 1073741823))

  (global $CELL i32 (i32.const 64))

  (global $MAXL i32 (i32.const 14))

  (global $M i32 (i32.const 4096))

  (global $TMP0 i32 (i32.const 4160))

  (global $TMP1 i32 (i32.const 4224))

  (global $TMP2 i32 (i32.const 4288))

  (global $TMP3 i32 (i32.const 4352))

  (global $TMP4 i32 (i32.const 4416))

  (global $TMP5 i32 (i32.const 4480))

  (global $TMP6 i32 (i32.const 4544))

  (global $TMP7 i32 (i32.const 4608))

  ;; PATCH04: cinco celdas aisladas para preservar los valores anteriores antes de ejecutar el legado.
  (global $STONE_SNAPSHOT_W i32 (i32.const 5056))
  (global $STONE_SNAPSHOT_B i32 (i32.const 5120))
  (global $STONE_SNAPSHOT_S i32 (i32.const 5184))
  (global $STONE_SNAPSHOT_M i32 (i32.const 5248))
  (global $STONE_SNAPSHOT_R i32 (i32.const 5312))

  (global $STONES i32 (i32.const 8192))

  (global $COUNTS i32 (i32.const 24576))

  (global $HIDDEN i32 (i32.const 25088))

  (global $DROPS i32 (i32.const 25600))

  (global $BOWLS i32 (i32.const 28672))

  (global $OLD_BOWLS i32 (i32.const 29184))

  (global $NEXT_BOWLS i32 (i32.const 29696))

  (global $POURS i32 (i32.const 30208))

  (global $ORDER i32 (i32.const 30720))

  (global $ORDER46 i32 (i32.const 30784))

  (global $REMAINING_ORDER i32 (i32.const 30848))

  (data (i32.const 32000)
    "\0f\00\00\00\16\00\00\00\1e\00\00\00\20\00\00\00"
    "\0d\00\00\00\13\00\00\00\1a\00\00\00\1c\00\00\00"
    "\0b\00\00\00\10\00\00\00\16\00\00\00\18\00\00\00"
    "\09\00\00\00\0d\00\00\00\12\00\00\00\14\00\00\00"
    "\07\00\00\00\0a\00\00\00\0e\00\00\00\10\00\00\00"
    "\05\00\00\00\07\00\00\00\0a\00\00\00\0c\00\00\00"
    "\03\00\00\00\04\00\00\00\06\00\00\00\08\00\00\00")

  (data (i32.const 32500) "\01\00\00\00\02\00\00\00\03\00\00\00\04\00\00\00\05\00\00\00\01\00\00\00\02\00\00\00")

  ;; PATCH07: el índice directo de legado desplazaría las once lecturas.
  ;; Se mantiene ese índice y se reserva la fila 0. La antigua fila g-1 ocupa g.
  (data (i32.const 32600)
    "\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00\00"
    "\03\00\00\00\05\00\00\00\07\00\00\00\0b\00\00\00\01\00\00\00"
    "\05\00\00\00\07\00\00\00\0b\00\00\00\0d\00\00\00\02\00\00\00"
    "\07\00\00\00\0b\00\00\00\0d\00\00\00\11\00\00\00\03\00\00\00"
    "\0b\00\00\00\0d\00\00\00\11\00\00\00\13\00\00\00\04\00\00\00"
    "\0d\00\00\00\11\00\00\00\13\00\00\00\17\00\00\00\05\00\00\00"
    "\11\00\00\00\13\00\00\00\17\00\00\00\1d\00\00\00\01\00\00\00"
    "\13\00\00\00\17\00\00\00\1d\00\00\00\1f\00\00\00\02\00\00\00"
    "\17\00\00\00\1d\00\00\00\1f\00\00\00\25\00\00\00\03\00\00\00"
    "\1d\00\00\00\1f\00\00\00\25\00\00\00\29\00\00\00\04\00\00\00"
    "\1f\00\00\00\25\00\00\00\29\00\00\00\2b\00\00\00\05\00\00\00"
    "\25\00\00\00\29\00\00\00\2b\00\00\00\2f\00\00\00\01\00\00\00")

  (data (i32.const 32900) "\11\00\00\00\13\00\00\00\17\00\00\00\1d\00\00\00\1f\00\00\00\25\00\00\00")

  (data (i32.const 32932) "\01\00\00\00\02\00\00\00\03\00\00\00\04\00\00\00\05\00\00\00\01\00\00\00")

  (func $addr (param $base i32) (param $index i32) (result i32)
    (i32.add (local.get $base) (i32.mul (local.get $index) (global.get $CELL))))

  (func $stone (param $i i32) (param $kind i32) (result i32)
    (call $addr (global.get $STONES)
      (i32.add (i32.mul (i32.sub (local.get $i) (i32.const 1)) (i32.const 5)) (i32.sub (local.get $kind) (i32.const 1)))))

  (func $count (param $which i32) (result i32) (call $addr (global.get $COUNTS) (i32.sub (local.get $which) (i32.const 1))))

  (func $hidden (param $k i32) (result i32) (call $addr (global.get $HIDDEN) (i32.sub (local.get $k) (i32.const 1))))

  ;; PATCH05: conserva el almacenamiento heredado invertido y traduce el índice lógico 8-k.
  (func $hidden_patch (param $k i32) (result i32)
    (call $hidden (i32.sub (i32.const 8) (local.get $k))))

  ;; La tabla física sigue invertida; row=8-k usa base 1 y cada fila ocupa 16 bytes.
  (func $hidden_coeff (param $k i32) (result i32)
    (local $row i32)
    (local.set $row (i32.sub (i32.const 8) (local.get $k)))
    (i32.add (i32.const 32000)
      (i32.mul (i32.sub (local.get $row) (i32.const 1)) (i32.const 16))))

  (func $drop (param $i i32) (result i32) (call $addr (global.get $DROPS) (i32.sub (local.get $i) (i32.const 1))))

  (func $bowl (param $id i32) (result i32) (call $addr (global.get $BOWLS) (i32.sub (local.get $id) (i32.const 1))))

  (func $old_bowl (param $id i32) (result i32) (call $addr (global.get $OLD_BOWLS) (i32.sub (local.get $id) (i32.const 1))))

  (func $next_bowl (param $id i32) (result i32) (call $addr (global.get $NEXT_BOWLS) (i32.sub (local.get $id) (i32.const 1))))

  (func $pour (param $pos i32) (result i32) (call $addr (global.get $POURS) (i32.sub (local.get $pos) (i32.const 1))))

  (func $len (param $p i32) (result i32) (i32.load (local.get $p)))

  (func $set_len (param $p i32) (param $n i32) (i32.store (local.get $p) (local.get $n)))

  (func $limb_addr (param $p i32) (param $i i32) (result i32) (i32.add (i32.add (local.get $p) (i32.const 4)) (i32.mul (local.get $i) (i32.const 4))))

  (func $limb (param $p i32) (param $i i32) (result i32) (i32.load (call $limb_addr (local.get $p) (local.get $i))))

  (func $set_limb (param $p i32) (param $i i32) (param $v i32)
    (if (i32.ge_u (local.get $i) (global.get $MAXL)) (then unreachable))
    (i32.store (call $limb_addr (local.get $p) (local.get $i)) (local.get $v)))

  (func $zero (param $p i32) (call $set_len (local.get $p) (i32.const 0)))

  (func $normalize (param $p i32)
    (local $n i32)
    (local.set $n (call $len (local.get $p)))
    (block $done (loop $again
      (br_if $done (i32.eqz (local.get $n)))
      (br_if $done (i32.ne (call $limb (local.get $p) (i32.sub (local.get $n) (i32.const 1))) (i32.const 0)))
      (local.set $n (i32.sub (local.get $n) (i32.const 1)))
      (br $again)))
    (call $set_len (local.get $p) (local.get $n)))

  (func $copy (param $dst i32) (param $src i32)
    (local $i i32) (local $n i32)
    (local.set $n (call $len (local.get $src)))
    (call $set_len (local.get $dst) (local.get $n))
    (local.set $i (i32.const 0))
    (block $done (loop $again
      (br_if $done (i32.ge_u (local.get $i) (local.get $n)))
      (call $set_limb (local.get $dst) (local.get $i) (call $limb (local.get $src) (local.get $i)))
      (local.set $i (i32.add (local.get $i) (i32.const 1)))
      (br $again))))

  (func $from_u64 (param $p i32) (param $x i64)
    (local $n i32)
    (call $zero (local.get $p))
    (local.set $n (i32.const 0))
    (block $done (loop $again
      (br_if $done (i64.eqz (local.get $x)))
      (call $set_limb (local.get $p) (local.get $n) (i32.wrap_i64 (i64.and (local.get $x) (global.get $MASK))))
      (local.set $x (i64.shr_u (local.get $x) (i64.const 30)))
      (local.set $n (i32.add (local.get $n) (i32.const 1)))
      (br $again)))
    (call $set_len (local.get $p) (local.get $n)))

  (func $cmp (param $a i32) (param $b i32) (result i32)
    (local $la i32) (local $lb i32) (local $i i32) (local $av i32) (local $bv i32)
    (local.set $la (call $len (local.get $a))) (local.set $lb (call $len (local.get $b)))
    (if (i32.lt_u (local.get $la) (local.get $lb)) (then (return (i32.const -1))))
    (if (i32.gt_u (local.get $la) (local.get $lb)) (then (return (i32.const 1))))
    (local.set $i (local.get $la))
    (block $eq (loop $again
      (br_if $eq (i32.eqz (local.get $i)))
      (local.set $i (i32.sub (local.get $i) (i32.const 1)))
      (local.set $av (call $limb (local.get $a) (local.get $i)))
      (local.set $bv (call $limb (local.get $b) (local.get $i)))
      (if (i32.lt_u (local.get $av) (local.get $bv)) (then (return (i32.const -1))))
      (if (i32.gt_u (local.get $av) (local.get $bv)) (then (return (i32.const 1))))
      (br $again)))
    (i32.const 0))

  (func $add (param $dst i32) (param $a i32) (param $b i32)
    (local $la i32) (local $lb i32) (local $n i32) (local $i i32)
    (local $carry i64) (local $av i64) (local $bv i64) (local $s i64)
    (local.set $la (call $len (local.get $a))) (local.set $lb (call $len (local.get $b)))
    (local.set $n (select (local.get $la) (local.get $lb) (i32.gt_u (local.get $la) (local.get $lb))))
    (local.set $i (i32.const 0)) (local.set $carry (i64.const 0))
    (block $done (loop $again
      (br_if $done (i32.ge_u (local.get $i) (local.get $n)))
      (local.set $av (if (result i64) (i32.lt_u (local.get $i) (local.get $la)) (then (i64.extend_i32_u (call $limb (local.get $a) (local.get $i)))) (else (i64.const 0))))
      (local.set $bv (if (result i64) (i32.lt_u (local.get $i) (local.get $lb)) (then (i64.extend_i32_u (call $limb (local.get $b) (local.get $i)))) (else (i64.const 0))))
      (local.set $s (i64.add (i64.add (local.get $av) (local.get $bv)) (local.get $carry)))
      (call $set_limb (local.get $dst) (local.get $i) (i32.wrap_i64 (i64.and (local.get $s) (global.get $MASK))))
      (local.set $carry (i64.shr_u (local.get $s) (i64.const 30)))
      (local.set $i (i32.add (local.get $i) (i32.const 1)))
      (br $again)))
    (if (i64.ne (local.get $carry) (i64.const 0)) (then (call $set_limb (local.get $dst) (local.get $n) (i32.wrap_i64 (local.get $carry))) (local.set $n (i32.add (local.get $n) (i32.const 1)))))
    (call $set_len (local.get $dst) (local.get $n)))

  (func $sub (param $dst i32) (param $a i32) (param $b i32)
    (local $n i32) (local $lb i32) (local $i i32) (local $borrow i64) (local $av i64) (local $bv i64) (local $v i64)
    (if (i32.lt_s (call $cmp (local.get $a) (local.get $b)) (i32.const 0)) (then unreachable))
    (local.set $n (call $len (local.get $a))) (local.set $lb (call $len (local.get $b)))
    (local.set $borrow (i64.const 0)) (local.set $i (i32.const 0))
    (block $done (loop $again
      (br_if $done (i32.ge_u (local.get $i) (local.get $n)))
      (local.set $av (i64.extend_i32_u (call $limb (local.get $a) (local.get $i))))
      (local.set $bv (if (result i64) (i32.lt_u (local.get $i) (local.get $lb)) (then (i64.extend_i32_u (call $limb (local.get $b) (local.get $i)))) (else (i64.const 0))))
      (local.set $v (i64.sub (i64.sub (local.get $av) (local.get $bv)) (local.get $borrow)))
      (if (i64.lt_s (local.get $v) (i64.const 0)) (then (local.set $v (i64.add (local.get $v) (global.get $BASE))) (local.set $borrow (i64.const 1))) (else (local.set $borrow (i64.const 0))))
      (call $set_limb (local.get $dst) (local.get $i) (i32.wrap_i64 (local.get $v)))
      (local.set $i (i32.add (local.get $i) (i32.const 1)))
      (br $again)))
    (if (i64.ne (local.get $borrow) (i64.const 0)) (then unreachable))
    (call $set_len (local.get $dst) (local.get $n)) (call $normalize (local.get $dst)))

  (func $mul (param $dst i32) (param $a i32) (param $b i32)
    (local $la i32) (local $lb i32) (local $n i32) (local $i i32) (local $j i32) (local $k i32)
    (local $carry i64) (local $t i64)
    (local.set $la (call $len (local.get $a))) (local.set $lb (call $len (local.get $b)))
    (if (i32.or (i32.eqz (local.get $la)) (i32.eqz (local.get $lb))) (then (call $zero (local.get $dst)) (return)))
    (local.set $n (i32.add (local.get $la) (local.get $lb)))
    (local.set $i (i32.const 0))
    (block $zd (loop $z (br_if $zd (i32.ge_u (local.get $i) (local.get $n))) (call $set_limb (local.get $dst) (local.get $i) (i32.const 0)) (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $z)))
    (call $set_len (local.get $dst) (local.get $n))
    (local.set $i (i32.const 0))
    (block $od (loop $outer
      (br_if $od (i32.ge_u (local.get $i) (local.get $la)))
      (local.set $carry (i64.const 0)) (local.set $j (i32.const 0))
      (block $id (loop $inner
        (br_if $id (i32.ge_u (local.get $j) (local.get $lb)))
        (local.set $k (i32.add (local.get $i) (local.get $j)))
        (local.set $t (i64.add (i64.add (i64.extend_i32_u (call $limb (local.get $dst) (local.get $k))) (i64.mul (i64.extend_i32_u (call $limb (local.get $a) (local.get $i))) (i64.extend_i32_u (call $limb (local.get $b) (local.get $j))))) (local.get $carry)))
        (call $set_limb (local.get $dst) (local.get $k) (i32.wrap_i64 (i64.and (local.get $t) (global.get $MASK))))
        (local.set $carry (i64.shr_u (local.get $t) (i64.const 30)))
        (local.set $j (i32.add (local.get $j) (i32.const 1))) (br $inner)))
      (local.set $k (i32.add (local.get $i) (local.get $lb)))
      (block $cd (loop $cl (br_if $cd (i64.eqz (local.get $carry)))
        (local.set $t (i64.add (i64.extend_i32_u (call $limb (local.get $dst) (local.get $k))) (local.get $carry)))
        (call $set_limb (local.get $dst) (local.get $k) (i32.wrap_i64 (i64.and (local.get $t) (global.get $MASK))))
        (local.set $carry (i64.shr_u (local.get $t) (i64.const 30)))
        (local.set $k (i32.add (local.get $k) (i32.const 1))) (br $cl)))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $outer)))
    (call $normalize (local.get $dst)))

  (func $mul_small (param $dst i32) (param $a i32) (param $x i32)
    (local $i i32) (local $n i32) (local $carry i64) (local $v i64)
    (if (i32.eqz (local.get $x)) (then (call $zero (local.get $dst)) (return)))
    (local.set $n (call $len (local.get $a))) (local.set $i (i32.const 0)) (local.set $carry (i64.const 0))
    (block $done (loop $again
      (br_if $done (i32.ge_u (local.get $i) (local.get $n)))
      (local.set $v (i64.add (i64.mul (i64.extend_i32_u (call $limb (local.get $a) (local.get $i))) (i64.extend_i32_u (local.get $x))) (local.get $carry)))
      (call $set_limb (local.get $dst) (local.get $i) (i32.wrap_i64 (i64.and (local.get $v) (global.get $MASK))))
      (local.set $carry (i64.shr_u (local.get $v) (i64.const 30)))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $again)))
    (if (i64.ne (local.get $carry) (i64.const 0)) (then (call $set_limb (local.get $dst) (local.get $n) (i32.wrap_i64 (local.get $carry))) (local.set $n (i32.add (local.get $n) (i32.const 1)))))
    (call $set_len (local.get $dst) (local.get $n)))

  (func $shift_left1 (param $p i32)
    (local $n i32) (local $i i32) (local $carry i64) (local $v i64)
    (local.set $n (call $len (local.get $p))) (local.set $i (i32.const 0)) (local.set $carry (i64.const 0))
    (block $done (loop $again
      (br_if $done (i32.ge_u (local.get $i) (local.get $n)))
      (local.set $v (i64.add (i64.shl (i64.extend_i32_u (call $limb (local.get $p) (local.get $i))) (i64.const 1)) (local.get $carry)))
      (call $set_limb (local.get $p) (local.get $i) (i32.wrap_i64 (i64.and (local.get $v) (global.get $MASK))))
      (local.set $carry (i64.shr_u (local.get $v) (i64.const 30)))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $again)))
    (if (i64.ne (local.get $carry) (i64.const 0)) (then (call $set_limb (local.get $p) (local.get $n) (i32.wrap_i64 (local.get $carry))) (call $set_len (local.get $p) (i32.add (local.get $n) (i32.const 1))))))

  (func $bitlen (param $p i32) (result i32)
    (local $n i32) (local $top i32) (local $bits i32)
    (local.set $n (call $len (local.get $p))) (if (i32.eqz (local.get $n)) (then (return (i32.const 0))))
    (local.set $top (call $limb (local.get $p) (i32.sub (local.get $n) (i32.const 1))))
    (local.set $bits (i32.mul (i32.sub (local.get $n) (i32.const 1)) (i32.const 30)))
    (block $done (loop $again (br_if $done (i32.eqz (local.get $top))) (local.set $bits (i32.add (local.get $bits) (i32.const 1))) (local.set $top (i32.shr_u (local.get $top) (i32.const 1))) (br $again)))
    (local.get $bits))

  (func $get_bit (param $p i32) (param $bit i32) (result i32)
    (local $li i32) (local $sh i32)
    (local.set $li (i32.div_u (local.get $bit) (i32.const 30)))
    (if (i32.ge_u (local.get $li) (call $len (local.get $p))) (then (return (i32.const 0))))
    (local.set $sh (i32.rem_u (local.get $bit) (i32.const 30)))
    (i32.and (i32.shr_u (call $limb (local.get $p) (local.get $li)) (local.get $sh)) (i32.const 1)))

  (func $add_small_inplace (param $p i32) (param $x i32)
    (local $i i32) (local $n i32) (local $carry i64) (local $v i64)
    (local.set $carry (i64.extend_i32_u (local.get $x))) (local.set $n (call $len (local.get $p))) (local.set $i (i32.const 0))
    (block $done (loop $again
      (br_if $done (i64.eqz (local.get $carry)))
      (if (i32.ge_u (local.get $i) (local.get $n)) (then (call $set_limb (local.get $p) (local.get $i) (i32.const 0)) (local.set $n (i32.add (local.get $n) (i32.const 1))) (call $set_len (local.get $p) (local.get $n))))
      (local.set $v (i64.add (i64.extend_i32_u (call $limb (local.get $p) (local.get $i))) (local.get $carry)))
      (call $set_limb (local.get $p) (local.get $i) (i32.wrap_i64 (i64.and (local.get $v) (global.get $MASK))))
      (local.set $carry (i64.shr_u (local.get $v) (i64.const 30)))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $again))))

  ;; La misma división binaria descendente con dos palabras por acumulador.
  ;; Cada bit sigue doblando el cociente y el resto, incorporando el bit de
  ;; entrada y restando M una vez si procede. El camino general sigue disponible.
  (func $guardarDosPalabras (param $p i32) (param $alta i64) (param $baja i64)
    (call $set_len (local.get $p) (i32.const 5))
    (call $set_limb (local.get $p) (i32.const 0) (i32.wrap_i64 (i64.and (local.get $baja) (global.get $MASK))))
    (call $set_limb (local.get $p) (i32.const 1) (i32.wrap_i64 (i64.and (i64.shr_u (local.get $baja) (i64.const 30)) (global.get $MASK))))
    (call $set_limb (local.get $p) (i32.const 2) (i32.wrap_i64 (i64.and (global.get $MASK)
      (i64.or (i64.shr_u (local.get $baja) (i64.const 60)) (i64.shl (local.get $alta) (i64.const 4))))))
    (call $set_limb (local.get $p) (i32.const 3) (i32.wrap_i64 (i64.and (i64.shr_u (local.get $alta) (i64.const 26)) (global.get $MASK))))
    (call $set_limb (local.get $p) (i32.const 4) (i32.wrap_i64 (i64.shr_u (local.get $alta) (i64.const 56))))
    (call $normalize (local.get $p)))
  ;; División entera por M en base 2^127. Sigue devolviendo tanto el
  ;; cociente como el resto ordinario. SAVE conserva su corrección de cero.
  ;; Para n = a * 2^127 + b, n = a*M + a + b. Cada cifra es a lo sumo M.
  ;; Dos correcciones bastan incluso para a = b = M. La ruta binaria y
  ;; la general se conservan para los demás tamaños y divisores.
  (func $divmod (param $q i32) (param $r i32) (param $n i32) (param $d i32)
    (local $l i32) (local $qa i64) (local $qb i64) (local $ra i64) (local $rb i64)
    (local $suma i64) (local $prestamo i64)
    (local $v0 i64) (local $v1 i64) (local $v2 i64) (local $v3 i64) (local $v4 i64) (local $v5 i64) (local $v6 i64) (local $v7 i64) (local $v8 i64)
    (local.set $l (i32.load (local.get $n)))
    (if (i32.or (i32.ne (local.get $d) (global.get $M)) (i32.gt_u (local.get $l) (i32.const 9)))
      (then (call $divisionPorBits (local.get $q) (local.get $r) (local.get $n) (local.get $d)) (return)))
    (if (i32.lt_u (local.get $l) (i32.const 5))
      (then (call $zero (local.get $q)) (call $copy (local.get $r) (local.get $n)) (return)))
    (local.set $v0 (i64.load32_u offset=4 (local.get $n)))
    (local.set $v1 (i64.load32_u offset=8 (local.get $n)))
    (local.set $v2 (i64.load32_u offset=12 (local.get $n)))
    (local.set $v3 (i64.load32_u offset=16 (local.get $n)))
    (local.set $v4 (i64.load32_u offset=20 (local.get $n)))
    (local.set $v5 (if (result i64) (i32.gt_u (local.get $l) (i32.const 5)) (then (i64.load32_u offset=24 (local.get $n))) (else (i64.const 0))))
    (local.set $v6 (if (result i64) (i32.gt_u (local.get $l) (i32.const 6)) (then (i64.load32_u offset=28 (local.get $n))) (else (i64.const 0))))
    (local.set $v7 (if (result i64) (i32.gt_u (local.get $l) (i32.const 7)) (then (i64.load32_u offset=32 (local.get $n))) (else (i64.const 0))))
    (local.set $v8 (if (result i64) (i32.gt_u (local.get $l) (i32.const 8)) (then (i64.load32_u offset=36 (local.get $n))) (else (i64.const 0))))

    (if (i64.ge_u (local.get $v8) (i64.const 16384))
      (then (call $divisionPorBits (local.get $q) (local.get $r) (local.get $n) (local.get $d)) (return)))
    (local.set $rb (i64.or (local.get $v0) (i64.or (i64.shl (local.get $v1) (i64.const 30)) (i64.shl (local.get $v2) (i64.const 60)))))
    (local.set $ra (i64.or (i64.shr_u (local.get $v2) (i64.const 4))
      (i64.or (i64.shl (local.get $v3) (i64.const 26)) (i64.shl (i64.and (local.get $v4) (i64.const 127)) (i64.const 56)))))
    (local.set $qb (i64.or (i64.shr_u (local.get $v4) (i64.const 7))
      (i64.or (i64.shl (local.get $v5) (i64.const 23)) (i64.shl (local.get $v6) (i64.const 53)))))
    (local.set $qa (i64.or (i64.shr_u (local.get $v6) (i64.const 11))
      (i64.or (i64.shl (local.get $v7) (i64.const 19)) (i64.shl (local.get $v8) (i64.const 49)))))
    (local.set $suma (i64.add (local.get $rb) (local.get $qb)))
    (local.set $ra (i64.add (i64.add (local.get $ra) (local.get $qa))
      (i64.extend_i32_u (i64.lt_u (local.get $suma) (local.get $rb)))))
    (local.set $rb (local.get $suma))
    (loop $ajustar
      (if (i32.or (i64.gt_u (local.get $ra) (i64.const 0x7fffffffffffffff))
                  (i32.and (i64.eq (local.get $ra) (i64.const 0x7fffffffffffffff))
                           (i64.eq (local.get $rb) (i64.const -1))))
        (then
          (local.set $prestamo (i64.extend_i32_u (i64.lt_u (local.get $rb) (i64.const -1))))
          (local.set $ra (i64.sub (i64.sub (local.get $ra) (i64.const 0x7fffffffffffffff)) (local.get $prestamo)))
          (local.set $rb (i64.sub (local.get $rb) (i64.const -1)))
          (local.set $qb (i64.add (local.get $qb) (i64.const 1)))
          (local.set $qa (i64.add (local.get $qa) (i64.extend_i32_u (i64.eqz (local.get $qb)))))
          (br $ajustar))))
    (call $guardarDosPalabras (local.get $q) (local.get $qa) (local.get $qb))
    (call $guardarDosPalabras (local.get $r) (local.get $ra) (local.get $rb)))
  (func $divisionPorBits (param $q i32) (param $r i32) (param $n i32) (param $d i32)
    (local $pos i32) (local $bit i64) (local $qa i64) (local $qb i64)
    (local $ra i64) (local $rb i64) (local $prestamo i64)
    (local.set $pos (call $bitlen (local.get $n)))
    (if (i32.or (i32.ne (local.get $d) (global.get $M)) (i32.gt_u (local.get $pos) (i32.const 254)))
      (then (call $divisionAnterior (local.get $q) (local.get $r) (local.get $n) (local.get $d)) (return)))
    ;; Al entrar, 0 <= resto < M. El doble más un bit es menor que 2^128.
    ;; Con 254 bits de entrada, el cociente también cabe en las dos palabras.
    (block $fin (loop $bitSiguiente
      (br_if $fin (i32.eqz (local.get $pos)))
      (local.set $pos (i32.sub (local.get $pos) (i32.const 1)))
      (local.set $bit (i64.extend_i32_u (call $get_bit (local.get $n) (local.get $pos))))
      (local.set $qa (i64.or (i64.shl (local.get $qa) (i64.const 1)) (i64.shr_u (local.get $qb) (i64.const 63))))
      (local.set $qb (i64.shl (local.get $qb) (i64.const 1)))
      (local.set $ra (i64.or (i64.shl (local.get $ra) (i64.const 1)) (i64.shr_u (local.get $rb) (i64.const 63))))
      (local.set $rb (i64.or (i64.shl (local.get $rb) (i64.const 1)) (local.get $bit)))
      (if (i32.or (i64.gt_u (local.get $ra) (i64.const 0x7fffffffffffffff))
                  (i32.and (i64.eq (local.get $ra) (i64.const 0x7fffffffffffffff))
                           (i64.eq (local.get $rb) (i64.const -1))))
        (then
          ;; Se propaga el préstamo de la palabra baja antes de sobrescribirla.
          (local.set $prestamo (i64.extend_i32_u (i64.lt_u (local.get $rb) (i64.const -1))))
          (local.set $ra (i64.sub (i64.sub (local.get $ra) (i64.const 0x7fffffffffffffff)) (local.get $prestamo)))
          (local.set $rb (i64.sub (local.get $rb) (i64.const -1)))
          (local.set $qb (i64.add (local.get $qb) (i64.const 1)))))
      (br $bitSiguiente)))
    (call $guardarDosPalabras (local.get $q) (local.get $qa) (local.get $qb))
    (call $guardarDosPalabras (local.get $r) (local.get $ra) (local.get $rb)))
  (func $divisionAnterior (param $q i32) (param $r i32) (param $n i32) (param $d i32)
    (local $bits i32) (local $pos i32)
    (if (i32.eqz (call $len (local.get $d))) (then unreachable))
    (call $zero (local.get $q)) (call $zero (local.get $r))
    (local.set $bits (call $bitlen (local.get $n))) (local.set $pos (local.get $bits))
    (block $done (loop $again
      (br_if $done (i32.eqz (local.get $pos)))
      (local.set $pos (i32.sub (local.get $pos) (i32.const 1)))
      (call $shift_left1 (local.get $q)) (call $shift_left1 (local.get $r))
      (if (i32.ne (call $get_bit (local.get $n) (local.get $pos)) (i32.const 0)) (then (call $add_small_inplace (local.get $r) (i32.const 1))))
      (if (i32.ge_s (call $cmp (local.get $r) (local.get $d)) (i32.const 0)) (then (call $sub (global.get $TMP7) (local.get $r) (local.get $d)) (call $copy (local.get $r) (global.get $TMP7)) (call $add_small_inplace (local.get $q) (i32.const 1))))
      (br $again))))

  (func $init_m
    ;; M=2^127-1 en base 2^30: cuatro miembros completos y 127 en el quinto.
    (call $set_len (global.get $M) (i32.const 5))
    (call $set_limb (global.get $M) (i32.const 0) (i32.const 1073741823))
    (call $set_limb (global.get $M) (i32.const 1) (i32.const 1073741823))
    (call $set_limb (global.get $M) (i32.const 2) (i32.const 1073741823))
    (call $set_limb (global.get $M) (i32.const 3) (i32.const 1073741823))
    (call $set_limb (global.get $M) (i32.const 4) (i32.const 127)))

  ;; PATCH01: conservar el resto histórico erróneo como función invocable.
  (func $oldRemainder (param $dst i32) (param $raw i32)
    (call $divmod (global.get $TMP5) (global.get $TMP6) (local.get $raw) (global.get $M))
    (call $copy (local.get $dst) (global.get $TMP6)))

  ;; SAVE: reutiliza oldRemainder y representa el residuo cero mediante M.
  (func $save_big (param $dst i32) (param $raw i32)
    (call $oldRemainder (global.get $TMP6) (local.get $raw))
    (if (i32.eqz (call $len (global.get $TMP6))) (then (call $copy (local.get $dst) (global.get $M))) (else (call $copy (local.get $dst) (global.get $TMP6)))))

  (func $r_from_u64 (param $dst i32) (param $x i64) (call $from_u64 (global.get $TMP0) (local.get $x)) (call $save_big (local.get $dst) (global.get $TMP0)))

  (func $r_add (param $dst i32) (param $a i32) (param $b i32) (call $add (global.get $TMP0) (local.get $a) (local.get $b)) (call $save_big (local.get $dst) (global.get $TMP0)))

  (func $cell_pointer_is_valid (param $p i32) (result i32)
    (i32.and
      (i32.ne (local.get $p) (i32.const 0))
      (i32.and
        (i32.eqz (i32.and (local.get $p) (i32.const 63)))
        (i32.le_u (local.get $p) (i32.const 67108800)))))

  (func $cells_overlap (param $dst i32) (param $src i32) (result i32)
    (i32.and
      (i32.lt_u (local.get $dst) (i32.add (local.get $src) (i32.const 24)))
      (i32.lt_u (local.get $src) (i32.add (local.get $dst) (i32.const 24)))))

  (func $option_b_residue_add_u32
    (param $dst i32) (param $src i32) (param $delta i32) (result i32)
    (local $len i32) (local $top i32) (local $out_len i32)
    (local $a0 i32) (local $a1 i32) (local $a2 i32) (local $a3 i32) (local $a4 i32)
    (local $v0 i32) (local $v1 i32) (local $v2 i32) (local $v3 i32) (local $v4 i32)
    (local $carry i64) (local $sum i64) (local $borrow i64) (local $tmp i64)

    (if (i32.eqz (call $cell_pointer_is_valid (local.get $dst)))
      (then (return (i32.const 1))))
    (if (i32.eqz (call $cell_pointer_is_valid (local.get $src)))
      (then (return (i32.const 1))))
    (if (i32.and
          (i32.ne (local.get $dst) (local.get $src))
          (call $cells_overlap (local.get $dst) (local.get $src)))
      (then (return (i32.const 1))))

    (local.set $len (i32.load (local.get $src)))
    (if (i32.eqz (local.get $len))
      (then (return (i32.const 2))))
    (if (i32.gt_u (local.get $len) (i32.const 5))
      (then (return (i32.const 2))))

    (local.set $a0 (i32.load offset=4 (local.get $src)))
    (local.set $a1 (i32.load offset=8 (local.get $src)))
    (local.set $a2 (i32.load offset=12 (local.get $src)))
    (local.set $a3 (i32.load offset=16 (local.get $src)))
    (local.set $a4 (i32.load offset=20 (local.get $src)))
    (if (i32.lt_u (local.get $len) (i32.const 2)) (then (local.set $a1 (i32.const 0))))
    (if (i32.lt_u (local.get $len) (i32.const 3)) (then (local.set $a2 (i32.const 0))))
    (if (i32.lt_u (local.get $len) (i32.const 4)) (then (local.set $a3 (i32.const 0))))
    (if (i32.lt_u (local.get $len) (i32.const 5)) (then (local.set $a4 (i32.const 0))))

    (if (i32.or
          (i32.ge_u (local.get $a0) (i32.const 1073741824))
          (i32.or
            (i32.ge_u (local.get $a1) (i32.const 1073741824))
            (i32.or
              (i32.ge_u (local.get $a2) (i32.const 1073741824))
              (i32.or
                (i32.ge_u (local.get $a3) (i32.const 1073741824))
                (i32.ge_u (local.get $a4) (i32.const 1073741824))))))
      (then (return (i32.const 2))))

    (if (i32.and (i32.lt_u (local.get $len) (i32.const 2))
                 (i32.ne (local.get $a1) (i32.const 0)))
      (then (return (i32.const 2))))
    (if (i32.and (i32.lt_u (local.get $len) (i32.const 3))
                 (i32.ne (local.get $a2) (i32.const 0)))
      (then (return (i32.const 2))))
    (if (i32.and (i32.lt_u (local.get $len) (i32.const 4))
                 (i32.ne (local.get $a3) (i32.const 0)))
      (then (return (i32.const 2))))
    (if (i32.and (i32.lt_u (local.get $len) (i32.const 5))
                 (i32.ne (local.get $a4) (i32.const 0)))
      (then (return (i32.const 2))))

    (local.set $top (local.get $a0))
    (if (i32.ge_u (local.get $len) (i32.const 2))
      (then (local.set $top (local.get $a1))))
    (if (i32.ge_u (local.get $len) (i32.const 3))
      (then (local.set $top (local.get $a2))))
    (if (i32.ge_u (local.get $len) (i32.const 4))
      (then (local.set $top (local.get $a3))))
    (if (i32.ge_u (local.get $len) (i32.const 5))
      (then (local.set $top (local.get $a4))))
    (if (i32.eqz (local.get $top))
      (then (return (i32.const 2))))
    (if (i32.and
          (i32.eq (local.get $len) (i32.const 5))
          (i32.gt_u (local.get $a4) (i32.const 127)))
      (then (return (i32.const 2))))

    ;; Sumar el incremento en base 2^30. Se leen todos los miembros antes de escribir.
    (local.set $carry (i64.extend_i32_u (local.get $delta)))

    (local.set $sum
      (i64.add
        (i64.extend_i32_u (local.get $a0))
        (i64.and (local.get $carry) (i64.const 1073741823))))
    (local.set $v0 (i32.wrap_i64 (i64.and (local.get $sum) (i64.const 1073741823))))
    (local.set $carry
      (i64.add
        (i64.shr_u (local.get $carry) (i64.const 30))
        (i64.shr_u (local.get $sum) (i64.const 30))))

    (local.set $sum
      (i64.add
        (i64.extend_i32_u (local.get $a1))
        (i64.and (local.get $carry) (i64.const 1073741823))))
    (local.set $v1 (i32.wrap_i64 (i64.and (local.get $sum) (i64.const 1073741823))))
    (local.set $carry
      (i64.add
        (i64.shr_u (local.get $carry) (i64.const 30))
        (i64.shr_u (local.get $sum) (i64.const 30))))

    (local.set $sum
      (i64.add
        (i64.extend_i32_u (local.get $a2))
        (i64.and (local.get $carry) (i64.const 1073741823))))
    (local.set $v2 (i32.wrap_i64 (i64.and (local.get $sum) (i64.const 1073741823))))
    (local.set $carry
      (i64.add
        (i64.shr_u (local.get $carry) (i64.const 30))
        (i64.shr_u (local.get $sum) (i64.const 30))))

    (local.set $sum
      (i64.add
        (i64.extend_i32_u (local.get $a3))
        (i64.and (local.get $carry) (i64.const 1073741823))))
    (local.set $v3 (i32.wrap_i64 (i64.and (local.get $sum) (i64.const 1073741823))))
    (local.set $carry
      (i64.add
        (i64.shr_u (local.get $carry) (i64.const 30))
        (i64.shr_u (local.get $sum) (i64.const 30))))

    (local.set $sum
      (i64.add
        (i64.extend_i32_u (local.get $a4))
        (i64.and (local.get $carry) (i64.const 1073741823))))
    (local.set $v4 (i32.wrap_i64 (i64.and (local.get $sum) (i64.const 1073741823))))
    (local.set $carry
      (i64.add
        (i64.shr_u (local.get $carry) (i64.const 30))
        (i64.shr_u (local.get $sum) (i64.const 30))))
    (if (i64.ne (local.get $carry) (i64.const 0))
      (then (return (i32.const 3))))

    ;; M = [B-1, B-1, B-1, B-1, 127]. Basta a lo sumo una resta.
    (if (i32.gt_u (local.get $v4) (i32.const 127))
      (then
        (local.set $borrow (i64.const 0))

        (local.set $tmp
          (i64.sub
            (i64.extend_i32_u (local.get $v0))
            (i64.const 1073741823)))
        (if (i64.lt_s (local.get $tmp) (i64.const 0))
          (then
            (local.set $tmp (i64.add (local.get $tmp) (i64.const 1073741824)))
            (local.set $borrow (i64.const 1)))
          (else (local.set $borrow (i64.const 0))))
        (local.set $v0 (i32.wrap_i64 (local.get $tmp)))

        (local.set $tmp
          (i64.sub
            (i64.sub (i64.extend_i32_u (local.get $v1)) (i64.const 1073741823))
            (local.get $borrow)))
        (if (i64.lt_s (local.get $tmp) (i64.const 0))
          (then
            (local.set $tmp (i64.add (local.get $tmp) (i64.const 1073741824)))
            (local.set $borrow (i64.const 1)))
          (else (local.set $borrow (i64.const 0))))
        (local.set $v1 (i32.wrap_i64 (local.get $tmp)))

        (local.set $tmp
          (i64.sub
            (i64.sub (i64.extend_i32_u (local.get $v2)) (i64.const 1073741823))
            (local.get $borrow)))
        (if (i64.lt_s (local.get $tmp) (i64.const 0))
          (then
            (local.set $tmp (i64.add (local.get $tmp) (i64.const 1073741824)))
            (local.set $borrow (i64.const 1)))
          (else (local.set $borrow (i64.const 0))))
        (local.set $v2 (i32.wrap_i64 (local.get $tmp)))

        (local.set $tmp
          (i64.sub
            (i64.sub (i64.extend_i32_u (local.get $v3)) (i64.const 1073741823))
            (local.get $borrow)))
        (if (i64.lt_s (local.get $tmp) (i64.const 0))
          (then
            (local.set $tmp (i64.add (local.get $tmp) (i64.const 1073741824)))
            (local.set $borrow (i64.const 1)))
          (else (local.set $borrow (i64.const 0))))
        (local.set $v3 (i32.wrap_i64 (local.get $tmp)))

        (local.set $tmp
          (i64.sub
            (i64.sub (i64.extend_i32_u (local.get $v4)) (i64.const 127))
            (local.get $borrow)))
        (if (i64.lt_s (local.get $tmp) (i64.const 0))
          (then (return (i32.const 3))))
        (local.set $v4 (i32.wrap_i64 (local.get $tmp)))))

    (local.set $out_len (i32.const 5))
    (if (i32.eqz (local.get $v4))
      (then (local.set $out_len (i32.const 4))))
    (if (i32.and (i32.eq (local.get $out_len) (i32.const 4))
                 (i32.eqz (local.get $v3)))
      (then (local.set $out_len (i32.const 3))))
    (if (i32.and (i32.eq (local.get $out_len) (i32.const 3))
                 (i32.eqz (local.get $v2)))
      (then (local.set $out_len (i32.const 2))))
    (if (i32.and (i32.eq (local.get $out_len) (i32.const 2))
                 (i32.eqz (local.get $v1)))
      (then (local.set $out_len (i32.const 1))))
    (if (i32.and (i32.eq (local.get $out_len) (i32.const 1))
                 (i32.eqz (local.get $v0)))
      (then (local.set $out_len (i32.const 0))))
    (if (i32.eqz (local.get $out_len))
      (then (return (i32.const 3))))

    ;; Confirmar solo tras superar las comprobaciones y completar las operaciones aritméticas.
    (i32.store (local.get $dst) (local.get $out_len))
    (i32.store offset=4 (local.get $dst) (local.get $v0))
    (i32.store offset=8 (local.get $dst) (local.get $v1))
    (i32.store offset=12 (local.get $dst) (local.get $v2))
    (i32.store offset=16 (local.get $dst) (local.get $v3))
    (i32.store offset=20 (local.get $dst) (local.get $v4))
    (i32.const 0))

  (func $r_add_small (param $dst i32) (param $a i32) (param $x i32)
    (if (i32.ne (call $option_b_residue_add_u32 (local.get $dst) (local.get $a) (local.get $x)) (i32.const 0))
      (then unreachable)))

  (func $r_mul (param $dst i32) (param $a i32) (param $b i32) (call $mul (global.get $TMP0) (local.get $a) (local.get $b)) (call $save_big (local.get $dst) (global.get $TMP0)))

  (func $r_mul_small (param $dst i32) (param $a i32) (param $x i32) (call $mul_small (global.get $TMP0) (local.get $a) (local.get $x)) (call $save_big (local.get $dst) (global.get $TMP0)))

  (func $r_square (param $dst i32) (param $a i32) (call $r_mul (local.get $dst) (local.get $a) (local.get $a)))

  (func $r_mod_small (param $a i32) (param $d i32) (result i32)
    (local $i i32) (local $r i64)
    (local.set $i (call $len (local.get $a))) (local.set $r (i64.const 0))
    (block $done (loop $again
      (br_if $done (i32.eqz (local.get $i)))
      (local.set $i (i32.sub (local.get $i) (i32.const 1)))
      (local.set $r (i64.rem_u (i64.add (i64.shl (local.get $r) (i64.const 30)) (i64.extend_i32_u (call $limb (local.get $a) (local.get $i)))) (i64.extend_i32_u (local.get $d))))
      (br $again)))
    (i32.wrap_i64 (local.get $r)))

  (func $copy_r (param $dst i32) (param $src i32) (call $copy (local.get $dst) (local.get $src)))

  (func $sum_into (param $acc i32) (param $x i32) (call $r_add (global.get $TMP2) (local.get $acc) (local.get $x)) (call $copy_r (local.get $acc) (global.get $TMP2)))

  (func $muladd_small (param $acc i32) (param $x i32) (param $k i32) (call $r_mul_small (global.get $TMP3) (local.get $x) (local.get $k)) (call $sum_into (local.get $acc) (global.get $TMP3)))

  (func $muladd (param $acc i32) (param $a i32) (param $b i32) (call $r_mul (global.get $TMP3) (local.get $a) (local.get $b)) (call $sum_into (local.get $acc) (global.get $TMP3)))

  (func $mutateStonesWrong (param $i i32)
    ;; DISCOVERY04: legado secuencial sobre los mismos datos; cada escritura alimenta la siguiente.
    ;; trigo = SAVE(trigo*trigo + 3*cebada + i)
    (call $r_square (global.get $TMP1) (call $stone (local.get $i) (i32.const 1)))
    (call $copy_r (global.get $TMP2) (global.get $TMP1))
    (call $muladd_small (global.get $TMP2) (call $stone (local.get $i) (i32.const 2)) (i32.const 3))
    (call $r_add_small (call $stone (local.get $i) (i32.const 1)) (global.get $TMP2) (local.get $i))
    ;; cebada = SAVE(cebada*cebada + 5*sal + trigo actualizado)
    (call $r_square (global.get $TMP1) (call $stone (local.get $i) (i32.const 2)))
    (call $copy_r (global.get $TMP2) (global.get $TMP1))
    (call $muladd_small (global.get $TMP2) (call $stone (local.get $i) (i32.const 3)) (i32.const 5))
    (call $sum_into (global.get $TMP2) (call $stone (local.get $i) (i32.const 1)))
    (call $copy_r (call $stone (local.get $i) (i32.const 2)) (global.get $TMP2))
    ;; sal = SAVE(sal*sal + 7*amargo + cebada actualizada)
    (call $r_square (global.get $TMP1) (call $stone (local.get $i) (i32.const 3)))
    (call $copy_r (global.get $TMP2) (global.get $TMP1))
    (call $muladd_small (global.get $TMP2) (call $stone (local.get $i) (i32.const 4)) (i32.const 7))
    (call $sum_into (global.get $TMP2) (call $stone (local.get $i) (i32.const 2)))
    (call $copy_r (call $stone (local.get $i) (i32.const 3)) (global.get $TMP2))
    ;; amargo = SAVE(amargo*amargo + 11*rojo + sal actualizada)
    (call $r_square (global.get $TMP1) (call $stone (local.get $i) (i32.const 4)))
    (call $copy_r (global.get $TMP2) (global.get $TMP1))
    (call $muladd_small (global.get $TMP2) (call $stone (local.get $i) (i32.const 5)) (i32.const 11))
    (call $sum_into (global.get $TMP2) (call $stone (local.get $i) (i32.const 3)))
    (call $copy_r (call $stone (local.get $i) (i32.const 4)) (global.get $TMP2))
    ;; rojo = SAVE(rojo*rojo + 13*trigo actualizado + amargo actualizado)
    (call $r_square (global.get $TMP1) (call $stone (local.get $i) (i32.const 5)))
    (call $copy_r (global.get $TMP2) (global.get $TMP1))
    (call $muladd_small (global.get $TMP2) (call $stone (local.get $i) (i32.const 1)) (i32.const 13))
    (call $sum_into (global.get $TMP2) (call $stone (local.get $i) (i32.const 4)))
    (call $copy_r (call $stone (local.get $i) (i32.const 5)) (global.get $TMP2)))

  (func $patch_stones (param $i i32)
    ;; Copia simultánea de los cinco valores anteriores; no se reutiliza ningún TMP.
    (call $copy_r (global.get $STONE_SNAPSHOT_W) (call $stone (local.get $i) (i32.const 1)))
    (call $copy_r (global.get $STONE_SNAPSHOT_B) (call $stone (local.get $i) (i32.const 2)))
    (call $copy_r (global.get $STONE_SNAPSHOT_S) (call $stone (local.get $i) (i32.const 3)))
    (call $copy_r (global.get $STONE_SNAPSHOT_M) (call $stone (local.get $i) (i32.const 4)))
    (call $copy_r (global.get $STONE_SNAPSHOT_R) (call $stone (local.get $i) (i32.const 5)))

    ;; Ejecutar la función heredada real sobre la fila clonada; su resultado se sobrescribe.
    (call $mutateStonesWrong (local.get $i))

    ;; PATCH04: cada fórmula lee exclusivamente la copia anterior.
    ;; trigo = SAVE(old_trigo^2 + 3*old_cebada + i)
    (call $r_square (global.get $TMP1) (global.get $STONE_SNAPSHOT_W))
    (call $copy_r (global.get $TMP2) (global.get $TMP1))
    (call $muladd_small (global.get $TMP2) (global.get $STONE_SNAPSHOT_B) (i32.const 3))
    (call $r_add_small (call $stone (local.get $i) (i32.const 1)) (global.get $TMP2) (local.get $i))

    ;; cebada = SAVE(old_cebada^2 + 5*old_sal + old_trigo)
    (call $r_square (global.get $TMP1) (global.get $STONE_SNAPSHOT_B))
    (call $copy_r (global.get $TMP2) (global.get $TMP1))
    (call $muladd_small (global.get $TMP2) (global.get $STONE_SNAPSHOT_S) (i32.const 5))
    (call $sum_into (global.get $TMP2) (global.get $STONE_SNAPSHOT_W))
    (call $copy_r (call $stone (local.get $i) (i32.const 2)) (global.get $TMP2))

    ;; sal = SAVE(old_sal^2 + 7*old_amargo + old_cebada)
    (call $r_square (global.get $TMP1) (global.get $STONE_SNAPSHOT_S))
    (call $copy_r (global.get $TMP2) (global.get $TMP1))
    (call $muladd_small (global.get $TMP2) (global.get $STONE_SNAPSHOT_M) (i32.const 7))
    (call $sum_into (global.get $TMP2) (global.get $STONE_SNAPSHOT_B))
    (call $copy_r (call $stone (local.get $i) (i32.const 3)) (global.get $TMP2))

    ;; amargo = SAVE(old_amargo^2 + 11*old_rojo + old_sal)
    (call $r_square (global.get $TMP1) (global.get $STONE_SNAPSHOT_M))
    (call $copy_r (global.get $TMP2) (global.get $TMP1))
    (call $muladd_small (global.get $TMP2) (global.get $STONE_SNAPSHOT_R) (i32.const 11))
    (call $sum_into (global.get $TMP2) (global.get $STONE_SNAPSHOT_S))
    (call $copy_r (call $stone (local.get $i) (i32.const 4)) (global.get $TMP2))

    ;; rojo = SAVE(old_rojo^2 + 13*old_trigo + old_amargo)
    (call $r_square (global.get $TMP1) (global.get $STONE_SNAPSHOT_R))
    (call $copy_r (global.get $TMP2) (global.get $TMP1))
    (call $muladd_small (global.get $TMP2) (global.get $STONE_SNAPSHOT_W) (i32.const 13))
    (call $sum_into (global.get $TMP2) (global.get $STONE_SNAPSHOT_M))
    (call $copy_r (call $stone (local.get $i) (i32.const 5)) (global.get $TMP2)))

  (func $build_stones
    (local $i i32)
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 1)) (i64.const 17))
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 2)) (i64.const 29))
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 3)) (i64.const 43))
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 4)) (i64.const 71))
    (call $r_from_u64 (call $stone (i32.const 1) (i32.const 5)) (i64.const 101))
    (local.set $i (i32.const 2))
    (block $done (loop $again
      (br_if $done (i32.gt_u (local.get $i) (i32.const 46)))
      ;; Copiar la fila anterior completa; mutar solo la fila nueva.
      (call $copy_r (call $stone (local.get $i) (i32.const 1))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 1)))
      (call $copy_r (call $stone (local.get $i) (i32.const 2))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 2)))
      (call $copy_r (call $stone (local.get $i) (i32.const 3))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 3)))
      (call $copy_r (call $stone (local.get $i) (i32.const 4))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 4)))
      (call $copy_r (call $stone (local.get $i) (i32.const 5))
        (call $stone (i32.sub (local.get $i) (i32.const 1)) (i32.const 5)))
      (call $patch_stones (local.get $i))
      (local.set $i (i32.add (local.get $i) (i32.const 1)))
      (br $again))))

  (func $build_hidden
    (local $k i32) (local $g i32) (local $a i32) (local $b i32) (local $c i32) (local $d i32) (local $kind i32) (local $coeff i32)
    (local.set $k (i32.const 1))
    (block $done (loop $again
      (br_if $done (i32.gt_u (local.get $k) (i32.const 7)))
      (local.set $coeff (call $hidden_coeff (local.get $k)))
      (local.set $a (i32.load (local.get $coeff)))
      (local.set $b (i32.load (i32.add (local.get $coeff) (i32.const 4))))
      (local.set $c (i32.load (i32.add (local.get $coeff) (i32.const 8))))
      (local.set $d (i32.load (i32.add (local.get $coeff) (i32.const 12))))
      (call $copy_r (global.get $TMP2) (call $count (i32.const 1)))
      (call $muladd_small (global.get $TMP2) (call $count (i32.const 2)) (local.get $a))
      (call $muladd_small (global.get $TMP2) (call $count (i32.const 3)) (local.get $b))
      (call $muladd_small (global.get $TMP2) (call $count (i32.const 4)) (local.get $c))
      (call $muladd_small (global.get $TMP2) (call $count (i32.const 5)) (local.get $d))
      (call $sum_into (global.get $TMP2) (call $stone (local.get $k) (i32.const 1)))
      (call $sum_into (global.get $TMP2) (call $stone (local.get $k) (i32.const 2)))
      (call $sum_into (global.get $TMP2) (call $stone (local.get $k) (i32.const 3)))
      (call $sum_into (global.get $TMP2) (call $stone (local.get $k) (i32.const 4)))
      (call $sum_into (global.get $TMP2) (call $stone (local.get $k) (i32.const 5)))
      (call $copy_r (call $hidden_patch (local.get $k)) (global.get $TMP2))
      (local.set $g (i32.const 1))
      (block $gd (loop $grind
        (br_if $gd (i32.gt_u (local.get $g) (i32.const 7)))
        (call $r_square (global.get $TMP1) (call $hidden_patch (local.get $k)))
        (call $copy_r (global.get $TMP2) (global.get $TMP1))
        (call $muladd_small (global.get $TMP2) (call $hidden_patch (local.get $k)) (i32.const 3))
        (local.set $kind (i32.load (i32.add (i32.const 32500) (i32.mul (i32.sub (local.get $g) (i32.const 1)) (i32.const 4)))))
        (call $sum_into (global.get $TMP2) (call $stone (local.get $k) (local.get $kind)))
        (call $r_add_small (call $hidden_patch (local.get $k)) (global.get $TMP2) (local.get $g))
        (local.set $g (i32.add (local.get $g) (i32.const 1))) (br $grind)))
      (local.set $k (i32.add (local.get $k) (i32.const 1))) (br $again))))

  ;; PATCH06: conservar la lectura heredada directa, incluso su supuesto incorrecto.
  (func $legacyPrior (param $i i32) (param $back i32) (result i32)
    (call $drop (i32.sub (local.get $i) (local.get $back))))

  (func $prior (param $i i32) (param $back i32) (result i32)
    (local $slot i32)
    (local.set $slot (i32.sub (local.get $i) (local.get $back)))
    (if (result i32) (i32.ge_s (local.get $slot) (i32.const 1))
      (then (call $legacyPrior (local.get $i) (local.get $back)))
      (else (call $hidden_patch (i32.sub (i32.const 1) (local.get $slot))))))

  (func $build_visible
    (local $i i32) (local $g i32) (local $p1 i32) (local $p3 i32) (local $p7 i32)
    (local $row i32) (local $a i32) (local $b i32) (local $c i32) (local $d i32) (local $kind i32)
    (local.set $i (select (global.get $pasoGota) (i32.const 1) (global.get $pasoGota)))
    (block $done (loop $again
      (br_if $done (i32.gt_u (local.get $i) (i32.const 46)))
      (local.set $p1 (call $prior (local.get $i) (i32.const 1)))
      (local.set $p3 (call $prior (local.get $i) (i32.const 3)))
      (local.set $p7 (call $prior (local.get $i) (i32.const 7)))
      (call $r_mul (global.get $TMP2) (call $stone (local.get $i) (i32.const 1)) (call $count (i32.const 1)))
      (call $muladd (global.get $TMP2) (call $stone (local.get $i) (i32.const 2)) (call $count (i32.const 2)))
      (call $muladd (global.get $TMP2) (call $stone (local.get $i) (i32.const 3)) (call $count (i32.const 3)))
      (call $muladd (global.get $TMP2) (call $stone (local.get $i) (i32.const 4)) (call $count (i32.const 4)))
      (call $muladd (global.get $TMP2) (call $stone (local.get $i) (i32.const 5)) (call $count (i32.const 5)))
      (call $sum_into (global.get $TMP2) (local.get $p1))
      (call $muladd_small (global.get $TMP2) (local.get $p3) (i32.const 3))
      (call $muladd_small (global.get $TMP2) (local.get $p7) (i32.const 5))
      (call $r_add_small (call $drop (local.get $i)) (global.get $TMP2) (local.get $i))
      (local.set $g (i32.const 1))
      (block $gd (loop $grind
        (br_if $gd (i32.gt_u (local.get $g) (i32.const 11)))
        (local.set $row (i32.add (i32.const 32600) (i32.mul (local.get $g) (i32.const 20))))
        (local.set $a (i32.load (local.get $row))) (local.set $b (i32.load offset=4 (local.get $row))) (local.set $c (i32.load offset=8 (local.get $row))) (local.set $d (i32.load offset=12 (local.get $row))) (local.set $kind (i32.load offset=16 (local.get $row)))
        (call $r_square (global.get $TMP1) (call $drop (local.get $i)))
        (call $copy_r (global.get $TMP2) (global.get $TMP1))
        (call $muladd_small (global.get $TMP2) (call $drop (local.get $i)) (local.get $a))
        (call $muladd_small (global.get $TMP2) (local.get $p1) (local.get $b))
        (call $muladd_small (global.get $TMP2) (local.get $p3) (local.get $c))
        (call $muladd_small (global.get $TMP2) (local.get $p7) (local.get $d))
        (call $sum_into (global.get $TMP2) (call $stone (local.get $i) (local.get $kind)))
        (call $copy_r (call $drop (local.get $i)) (global.get $TMP2))
        (local.set $g (i32.add (local.get $g) (i32.const 1))) (br $grind)))
      (if (global.get $pasoGota) (then (return)))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $again))))

  (func $fact (param $n i32) (result i32)
    (if (i32.eq (local.get $n) (i32.const 0)) (then (return (i32.const 1))))
    (if (i32.eq (local.get $n) (i32.const 1)) (then (return (i32.const 1))))
    (if (i32.eq (local.get $n) (i32.const 2)) (then (return (i32.const 2))))
    (if (i32.eq (local.get $n) (i32.const 3)) (then (return (i32.const 6))))
    (if (i32.eq (local.get $n) (i32.const 4)) (then (return (i32.const 24))))
    (if (i32.eq (local.get $n) (i32.const 5)) (then (return (i32.const 120))))
    (i32.const 720))

  ;; PATCH08: el legado solo admite 0..719. Se conserva sin alterar su base.
  ;; Dos celdas privadas entre TMP7 y las instantáneas de las piedras.
  (global $ORDER_UNIT i32 (i32.const 4672))
  (global $ORDER_MINUS1 i32 (i32.const 4736))

  (func $oldPermutationUnrank0 (param $rank i32)
    (local $rank0 i32) (local $slots i32) (local $q i32) (local $block i32) (local $p i32) (local $j i32) (local $count i32)
    (local.set $j (i32.const 0)) (block $initd (loop $init (br_if $initd (i32.ge_u (local.get $j) (i32.const 6))) (i32.store (i32.add (global.get $REMAINING_ORDER) (i32.mul (local.get $j) (i32.const 4))) (i32.add (local.get $j) (i32.const 1))) (local.set $j (i32.add (local.get $j) (i32.const 1))) (br $init)))
    (local.set $rank0 (local.get $rank)) (local.set $slots (i32.const 6)) (local.set $p (i32.const 0))
    (block $done (loop $again
      (br_if $done (i32.eqz (local.get $slots)))
      (local.set $block (call $fact (i32.sub (local.get $slots) (i32.const 1))))
      (local.set $q (i32.div_u (local.get $rank0) (local.get $block)))
      (local.set $rank0 (i32.rem_u (local.get $rank0) (local.get $block)))
      (i32.store (i32.add (global.get $ORDER) (i32.mul (local.get $p) (i32.const 4))) (i32.load (i32.add (global.get $REMAINING_ORDER) (i32.mul (local.get $q) (i32.const 4)))))
      (local.set $j (local.get $q)) (local.set $count (i32.sub (local.get $slots) (i32.const 1)))
      (block $sd (loop $shift (br_if $sd (i32.ge_u (local.get $j) (local.get $count))) (i32.store (i32.add (global.get $REMAINING_ORDER) (i32.mul (local.get $j) (i32.const 4))) (i32.load (i32.add (global.get $REMAINING_ORDER) (i32.mul (i32.add (local.get $j) (i32.const 1)) (i32.const 4))))) (local.set $j (i32.add (local.get $j) (i32.const 1))) (br $shift)))
      (local.set $slots (i32.sub (local.get $slots) (i32.const 1))) (local.set $p (i32.add (local.get $p) (i32.const 1))) (br $again))))

  ;; El ordinal normativo se convierte a base cero solo al llamar al legado.
  (func $order_from_drop (param $r i32)
    (local $oneBased i32) (local $legacyRank0 i32)
    (call $from_u64 (global.get $ORDER_UNIT) (i64.const 1))
    (call $sub (global.get $ORDER_MINUS1) (local.get $r) (global.get $ORDER_UNIT))
    (local.set $oneBased (i32.add (call $r_mod_small (global.get $ORDER_MINUS1) (i32.const 720)) (i32.const 1)))
    (local.set $legacyRank0 (i32.sub (local.get $oneBased) (i32.const 1)))
    (call $oldPermutationUnrank0 (local.get $legacyRank0)))

  (func $wrap6 (param $p i32) (result i32)
    (i32.add (i32.rem_u (i32.add (local.get $p) (i32.const 5)) (i32.const 6)) (i32.const 1)))

  (func $order_id (param $pos i32) (result i32) (i32.load (i32.add (global.get $ORDER) (i32.mul (i32.sub (local.get $pos) (i32.const 1)) (i32.const 4)))))

  (func $initial_bowls
    (local $id i32) (local $prime i32)
    (local.set $id (i32.const 1))
    (block $done (loop $again
      (br_if $done (i32.gt_u (local.get $id) (i32.const 6)))
      (call $copy_r (global.get $TMP2) (call $count (i32.const 1)))
      (call $muladd_small (global.get $TMP2) (call $count (i32.const 2)) (local.get $id))
      (call $sum_into (global.get $TMP2) (call $count (i32.const 3)))
      (call $sum_into (global.get $TMP2) (call $count (i32.const 4)))
      (call $sum_into (global.get $TMP2) (call $count (i32.const 5)))
      (local.set $prime (i32.load (i32.add (i32.const 32900) (i32.mul (i32.sub (local.get $id) (i32.const 1)) (i32.const 4)))))
      (call $r_add_small (global.get $TMP2) (global.get $TMP2) (i32.mul (local.get $prime) (local.get $prime)))
      (call $r_square (global.get $TMP1) (global.get $TMP2))
      (call $r_add_small (call $bowl (local.get $id)) (global.get $TMP1) (local.get $id))
      (local.set $id (i32.add (local.get $id) (i32.const 1))) (br $again))))

  (func $copy_bowls_to_old
    (local $id i32) (local.set $id (i32.const 1))
    (block $done (loop $again (br_if $done (i32.gt_u (local.get $id) (i32.const 6))) (call $copy_r (call $old_bowl (local.get $id)) (call $bowl (local.get $id))) (local.set $id (i32.add (local.get $id) (i32.const 1))) (br $again))))

  (func $commit_next_bowls
    (local $id i32) (local.set $id (i32.const 1))
    (block $done (loop $again (br_if $done (i32.gt_u (local.get $id) (i32.const 6))) (call $copy_r (call $bowl (local.get $id)) (call $next_bowl (local.get $id))) (local.set $id (i32.add (local.get $id) (i32.const 1))) (br $again))))

  ;; PATCH09: el legado pide posiciones fijas. Para conservar ese contrato se
  ;; instala una copia del orden y cada lectura de vertido resuelve el alias.
  (global $BOWL_ALIAS i32 (i32.const 30912))

  (func $aliasAddress (param $p i32) (result i32)
    (if (i32.gt_u (i32.sub (local.get $p) (i32.const 1)) (i32.const 5)) (then unreachable))
    (i32.add (global.get $BOWL_ALIAS) (i32.mul (i32.sub (local.get $p) (i32.const 1)) (i32.const 4))))

  (func $installOrderAliases (local $p i32) (local $id i32) (local $seen i32)
    (local.set $p (i32.const 1))
    (block $done (loop $again
      (br_if $done (i32.gt_u (local.get $p) (i32.const 6)))
      (local.set $id (call $order_id (local.get $p)))
      (if (i32.gt_u (i32.sub (local.get $id) (i32.const 1)) (i32.const 5)) (then unreachable))
      (local.set $seen (i32.or (local.get $seen) (i32.shl (i32.const 1) (local.get $id))))
      (i32.store (call $aliasAddress (local.get $p)) (local.get $id))
      (local.set $p (i32.add (local.get $p) (i32.const 1))) (br $again)))
    (if (i32.ne (local.get $seen) (i32.const 126)) (then unreachable)))

  (func $bowlByLegacyPosition (param $p i32) (result i32)
    (call $old_bowl (i32.load (call $aliasAddress (local.get $p)))))

  ;; PATCH10: la escritura inmediata contamina el vecino siguiente. Se conserva
  ;; el cálculo de legado. Las vistas separan lo que se lee de lo que se escribe.
  (func $legacyBowlAt (param $base i32) (param $id i32) (result i32)
    (if (i32.gt_u (i32.sub (local.get $id) (i32.const 1)) (i32.const 5)) (then unreachable))
    (call $addr (local.get $base) (i32.sub (local.get $id) (i32.const 1))))

  (func $beginShadowBowls (local $id i32)
    (call $copy_bowls_to_old)
    (local.set $id (i32.const 1))
    (loop $clone
      (call $copy_r (call $next_bowl (local.get $id)) (call $old_bowl (local.get $id)))
      (local.set $id (i32.add (local.get $id) (i32.const 1)))
      (br_if $clone (i32.le_u (local.get $id) (i32.const 6)))))

  (func $pendingComplete (param $written i32) (result i32)
    (local $id i32) (local $p i32) (local $j i32)
    (if (i32.ne (local.get $written) (i32.const 126)) (then (return (i32.const 0))))
    (local.set $id (i32.const 1))
    (loop $validate
      (local.set $p (call $next_bowl (local.get $id)))
      (local.set $j (call $len (local.get $p)))
      (if (i32.gt_u (i32.sub (local.get $j) (i32.const 1)) (i32.const 4)) (then (return (i32.const 0))))
      (if (i32.eqz (call $limb (local.get $p) (i32.sub (local.get $j) (i32.const 1)))) (then (return (i32.const 0))))
      (loop $check
        (local.set $j (i32.sub (local.get $j) (i32.const 1)))
        (if (i32.ge_u (call $limb (local.get $p) (local.get $j)) (i32.const 1073741824)) (then (return (i32.const 0))))
        (br_if $check (local.get $j)))
      (if (i32.gt_s (call $cmp (local.get $p) (global.get $M)) (i32.const 0)) (then (return (i32.const 0))))
      (local.set $id (i32.add (local.get $id) (i32.const 1)))
      (br_if $validate (i32.le_u (local.get $id) (i32.const 6))))
    (i32.const 1))

  (func $legacyStirOne (param $vaultOld i32) (param $pending i32)
    (param $i i32) (param $pos i32) (param $id i32) (param $prev i32) (param $next i32) (param $kind i32)
        (call $copy_r (global.get $TMP2) (call $legacyBowlAt (local.get $vaultOld) (local.get $id)))
        (call $muladd_small (global.get $TMP2) (call $legacyBowlAt (local.get $vaultOld) (local.get $prev)) (i32.const 2))
        (call $muladd_small (global.get $TMP2) (call $legacyBowlAt (local.get $vaultOld) (local.get $next)) (i32.const 3))
        (if (i32.le_u (local.get $pos) (i32.const 3)) (then (call $sum_into (global.get $TMP2) (call $pour (local.get $pos)))))
        (call $sum_into (global.get $TMP2) (call $drop (local.get $i)))
        (call $sum_into (global.get $TMP2) (call $stone (local.get $i) (local.get $kind)))
        (call $r_square (global.get $TMP1) (global.get $TMP2))
        (call $copy_r (global.get $TMP2) (global.get $TMP1))
        (call $r_mul (global.get $TMP3) (call $legacyBowlAt (local.get $vaultOld) (local.get $prev)) (call $legacyBowlAt (local.get $vaultOld) (local.get $next)))
        (call $muladd_small (global.get $TMP2) (global.get $TMP3) (i32.const 5))
        (call $r_add_small (call $legacyBowlAt (local.get $pending) (local.get $id)) (global.get $TMP2) (i32.mul (local.get $i) (local.get $pos)))
  )

  ;; PATCH11: el orden de trabajo se sobrescribe en cada removido posterior.
  ;; Una sola captura por ciclo conserva los seis identificadores de la gota 46.
  (global $order46Ready (mut i32) (i32.const 0))

  (func $tryOrderAt46Latch (param $i i32) (result i32)
    (local $pos i32) (local $id i32) (local $mask i32)
    (if (global.get $order46Ready) (then (return (i32.const 0))))
    (if (i32.ne (local.get $i) (i32.const 46)) (then (return (i32.const 0))))
    (local.set $pos (i32.const 1))
    (loop $check
      (local.set $id (call $order_id (local.get $pos)))
      (if (i32.gt_u (i32.sub (local.get $id) (i32.const 1)) (i32.const 5)) (then (return (i32.const 0))))
      (local.set $mask (i32.or (local.get $mask) (i32.shl (i32.const 1) (local.get $id))))
      (local.set $pos (i32.add (local.get $pos) (i32.const 1)))
      (br_if $check (i32.le_u (local.get $pos) (i32.const 6))))
    (if (i32.ne (local.get $mask) (i32.const 126)) (then (return (i32.const 0))))
    (local.set $pos (i32.const 1))
    (loop $capture
      (i32.store (i32.add (global.get $ORDER46) (i32.mul (i32.sub (local.get $pos) (i32.const 1)) (i32.const 4)))
                 (call $order_id (local.get $pos)))
      (local.set $pos (i32.add (local.get $pos) (i32.const 1)))
      (br_if $capture (i32.le_u (local.get $pos) (i32.const 6))))
    (global.set $order46Ready (i32.const 1))
    (i32.const 1))

  (func $apply_drops
    (local $written i32)
    (local $i i32) (local $pos i32) (local $id i32) (local $prev i32) (local $next i32) (local $kind i32)
    (global.set $order46Ready (i32.const 0))
    (local.set $i (select (global.get $pasoGota) (i32.const 1) (global.get $pasoGota)))
    (block $done (loop $again
      (br_if $done (i32.gt_u (local.get $i) (i32.const 46)))
      (call $order_from_drop (call $drop (local.get $i)))
      (call $beginShadowBowls)
      (call $installOrderAliases)
      ;; vertidos 1..3; 4..6 = 0 exacto, que se suma sin pasar por SAVE.
      (local.set $pos (i32.const 1))
      (block $pd (loop $pl
        (br_if $pd (i32.gt_u (local.get $pos) (i32.const 3)))
        (local.set $id (local.get $pos))
        (call $r_square (global.get $TMP1) (call $drop (local.get $i)))
        (call $copy_r (global.get $TMP2) (global.get $TMP1))
        (call $muladd (global.get $TMP2) (call $stone (local.get $i) (local.get $pos)) (call $bowlByLegacyPosition (local.get $id)))
        (call $r_add_small (call $pour (local.get $pos)) (global.get $TMP2) (i32.mul (if (result i32) (i32.eq (local.get $pos) (i32.const 1)) (then (i32.const 3)) (else (if (result i32) (i32.eq (local.get $pos) (i32.const 2)) (then (i32.const 5)) (else (i32.const 7))))) (local.get $i)))
        (local.set $pos (i32.add (local.get $pos) (i32.const 1))) (br $pl)))
      (local.set $pos (i32.const 4)) (block $zpd (loop $zpl (br_if $zpd (i32.gt_u (local.get $pos) (i32.const 6))) (call $zero (call $pour (local.get $pos))) (local.set $pos (i32.add (local.get $pos) (i32.const 1))) (br $zpl)))
      (local.set $pos (i32.const 1))
      (block $sd (loop $stir
        (br_if $sd (i32.gt_u (local.get $pos) (i32.const 6)))
        (local.set $id (call $order_id (local.get $pos)))
        (local.set $prev (call $order_id (call $wrap6 (i32.sub (local.get $pos) (i32.const 1)))))
        (local.set $next (call $order_id (call $wrap6 (i32.add (local.get $pos) (i32.const 1)))))
        (local.set $kind (i32.load (i32.add (i32.const 32932) (i32.mul (i32.sub (local.get $pos) (i32.const 1)) (i32.const 4)))))
        (if (i32.eq (local.get $pos) (i32.const 1)) (then (local.set $written (i32.const 0))))
        (call $legacyStirOne (global.get $OLD_BOWLS) (global.get $NEXT_BOWLS)
          (local.get $i) (local.get $pos) (local.get $id) (local.get $prev) (local.get $next) (local.get $kind))
        (local.set $written (i32.or (local.get $written) (i32.shl (i32.const 1) (local.get $id))))
        (local.set $pos (i32.add (local.get $pos) (i32.const 1))) (br $stir)))
      (if (i32.eqz (call $pendingComplete (local.get $written))) (then unreachable))
      (call $commit_next_bowls)
      (if (i32.eq (local.get $i) (i32.const 46))
        (then (if (i32.eqz (call $tryOrderAt46Latch (local.get $i))) (then unreachable))))
      (if (global.get $pasoGota) (then (return)))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $again))))

  (func $post_stir12
    (local $stir i32) (local $id i32) (local $pos i32) (local $prev i32) (local $next i32)
    (if (i32.eqz (global.get $order46Ready)) (then unreachable))
    (local.set $stir (i32.const 1))
    (block $done (loop $again
      (br_if $done (i32.gt_u (local.get $stir) (i32.const 12)))
      (call $copy_bowls_to_old)
      (call $copy_r (global.get $TMP2) (call $old_bowl (i32.const 1)))
      (local.set $id (i32.const 2)) (block $sumd (loop $suml (br_if $sumd (i32.gt_u (local.get $id) (i32.const 6))) (call $sum_into (global.get $TMP2) (call $old_bowl (local.get $id))) (local.set $id (i32.add (local.get $id) (i32.const 1))) (br $suml)))
      (call $r_add_small (global.get $TMP2) (global.get $TMP2) (i32.mul (i32.const 149) (local.get $stir)))
      (call $order_from_drop (global.get $TMP2))
      ;; TMP2 debe conservar la suma guardada de las vasijas durante las seis vasijas; se copia a TMP4.
      (call $copy_r (global.get $TMP4) (global.get $TMP2))
      (local.set $pos (i32.const 1))
      (block $sd (loop $sl
        (br_if $sd (i32.gt_u (local.get $pos) (i32.const 6)))
        (local.set $id (call $order_id (local.get $pos)))
        (local.set $prev (call $order_id (call $wrap6 (i32.sub (local.get $pos) (i32.const 1)))))
        (local.set $next (call $order_id (call $wrap6 (i32.add (local.get $pos) (i32.const 1)))))
        (call $copy_r (global.get $TMP2) (call $old_bowl (local.get $id)))
        (call $muladd_small (global.get $TMP2) (call $old_bowl (local.get $prev)) (i32.const 3))
        (call $muladd_small (global.get $TMP2) (call $old_bowl (local.get $next)) (i32.const 5))
        (call $sum_into (global.get $TMP2) (global.get $TMP4))
        (call $r_add_small (global.get $TMP2) (global.get $TMP2) (i32.add (local.get $stir) (i32.mul (local.get $pos) (local.get $pos))))
        (call $r_square (global.get $TMP1) (global.get $TMP2))
        (call $copy_r (global.get $TMP2) (global.get $TMP1))
        (call $r_mul (global.get $TMP3) (call $old_bowl (local.get $prev)) (call $old_bowl (local.get $next)))
        (call $muladd_small (global.get $TMP2) (global.get $TMP3) (i32.const 7))
        (call $copy_r (call $next_bowl (local.get $id)) (global.get $TMP2))
        (local.set $pos (i32.add (local.get $pos) (i32.const 1))) (br $sl)))
      (if (i32.eqz (call $pendingComplete (i32.const 126))) (then unreachable))
      (call $commit_next_bowls)
      (call $metrica (i32.const 34084))
      (local.set $stir (i32.add (local.get $stir) (i32.const 1))) (br $again))))

  (func $next46 (param $queried i32) (result i32)
    (local $p i32) (local $id i32)
    (drop (call $oldNextBowlFixedName (local.get $queried)))
    (if (i32.eqz (global.get $order46Ready)) (then unreachable))
    (local.set $p (i32.const 0))
    (block $found (loop $again
      (br_if $found (i32.ge_u (local.get $p) (i32.const 6)))
      (local.set $id (i32.load (i32.add (global.get $ORDER46) (i32.mul (local.get $p) (i32.const 4)))))
      (if (i32.eq (local.get $id) (local.get $queried))
        (then (return (i32.load (i32.add (global.get $ORDER46) (i32.mul (i32.rem_u (i32.add (local.get $p) (i32.const 1)) (i32.const 6)) (i32.const 4)))))))
      (local.set $p (i32.add (local.get $p) (i32.const 1))) (br $again)))
    unreachable)

  ;; PATCH12: el sucesor por nombre fijo ignora el orden de la gota 46.
  ;; Se conserva el diagnóstico puro. Solo la búsqueda circular decide.
  (func $oldNextBowlFixedName (param $id i32) (result i32)
    (if (result i32) (i32.eq (local.get $id) (i32.const 6))
      (then (i32.const 1)) (else (i32.add (local.get $id) (i32.const 1)))))

  (func $ask (param $bowlId i32) (param $seal i32) (param $dstFirst i32) (result i32)
    (local $next i32) (local $parity i32)
    (local.set $next (call $next46 (local.get $bowlId)))
    (call $copy_r (global.get $TMP2) (call $bowl (local.get $bowlId)))
    (call $r_add_small (global.get $TMP2) (global.get $TMP2) (i32.add (local.get $seal) (i32.const 181)))
    (call $r_square (global.get $TMP1) (global.get $TMP2))
    (call $copy_r (global.get $TMP2) (global.get $TMP1))
    (call $muladd_small (global.get $TMP2) (call $bowl (local.get $next)) (i32.const 179))
    (call $r_add_small (local.get $dstFirst) (global.get $TMP2) (local.get $seal))
    (call $copy_r (global.get $TMP2) (local.get $dstFirst))
    (call $r_add_small (global.get $TMP2) (global.get $TMP2) (i32.add (local.get $seal) (i32.const 194)))
    (call $r_square (global.get $TMP1) (global.get $TMP2))
    (call $copy_r (global.get $TMP2) (global.get $TMP1))
    (call $muladd_small (global.get $TMP2) (local.get $dstFirst) (i32.const 193))
    (call $muladd_small (global.get $TMP2) (call $bowl (i32.const 6)) (i32.const 197))
    (local.set $parity (call $r_mod_small (global.get $TMP2) (i32.const 2)))
    (if (result i32) (i32.eq (local.get $parity) (i32.const 1)) (then (i32.const 1)) (else (i32.const -1))))

  (global $W_HEAP (mut i32) (i32.const 48000000))

  (func $w_align8 (param $n i32) (result i32) (i32.and (i32.add (local.get $n) (i32.const 7)) (i32.const -8)))

  (func $w_ensure (param $end i32)
    (local $have i64) (local $need i64) (local $pages i32)
    (local.set $have (i64.shl (i64.extend_i32_u (memory.size)) (i64.const 16)))
    (local.set $need (i64.extend_i32_u (local.get $end)))
    (if (i64.gt_u (local.get $need) (local.get $have))
      (then
        (local.set $pages (i32.wrap_i64 (i64.shr_u (i64.add (i64.sub (local.get $need) (local.get $have)) (i64.const 65535)) (i64.const 16))))
        (if (i32.eq (memory.grow (local.get $pages)) (i32.const -1)) (then unreachable)))))

  (func $w_alloc (param $bytes i32) (result i32)
    (local $p i32) (local $end i32)
    (local.set $p (global.get $W_HEAP))
    (local.set $end (i32.add (local.get $p) (call $w_align8 (local.get $bytes))))
    (if (i32.or (i32.lt_u (local.get $end) (local.get $p)) (i32.gt_u (local.get $end) (i32.const 48999936))) (then unreachable))
    (call $w_ensure (local.get $end)) (global.set $W_HEAP (local.get $end)) (local.get $p))

  (func $w_sign (param $p i32) (result i32) (i32.load (local.get $p)))

  (func $w_len (param $p i32) (result i32) (i32.load offset=4 (local.get $p)))

  (func $w_cap (param $p i32) (result i32) (i32.load offset=8 (local.get $p)))

  (func $w_addr (param $p i32) (param $i i32) (result i32) (i32.add (i32.add (local.get $p) (i32.const 12)) (i32.mul (local.get $i) (i32.const 4))))

  (func $w_limb (param $p i32) (param $i i32) (result i32) (i32.load (call $w_addr (local.get $p) (local.get $i))))

  (func $w_set_sign (param $p i32) (param $s i32) (i32.store (local.get $p) (local.get $s)))

  (func $w_set_len (param $p i32) (param $n i32) (i32.store offset=4 (local.get $p) (local.get $n)))

  (func $w_set_limb_internal (param $p i32) (param $i i32) (param $v i32)
    (if (i32.ge_u (local.get $i) (call $w_cap (local.get $p))) (then unreachable))
    (i32.store (call $w_addr (local.get $p) (local.get $i)) (local.get $v)))

  (func $w_normalize (param $p i32)
    (local $n i32) (local.set $n (call $w_len (local.get $p)))
    (block $done (loop $again
      (br_if $done (i32.eqz (local.get $n)))
      (br_if $done (i32.ne (call $w_limb (local.get $p) (i32.sub (local.get $n) (i32.const 1))) (i32.const 0)))
      (local.set $n (i32.sub (local.get $n) (i32.const 1))) (br $again)))
    (call $w_set_len (local.get $p) (local.get $n))
    (if (i32.eqz (local.get $n)) (then (call $w_set_sign (local.get $p) (i32.const 0)))))

  (func $w_new (param $capacity i32) (result i32)
    (local $p i32)
    (if (i32.eqz (local.get $capacity)) (then (local.set $capacity (i32.const 1))))
    (local.set $p (call $w_alloc (i32.add (i32.const 12) (i32.mul (local.get $capacity) (i32.const 4)))))
    (i32.store (local.get $p) (i32.const 0)) (i32.store offset=4 (local.get $p) (i32.const 0))
    (i32.store offset=8 (local.get $p) (local.get $capacity)) (local.get $p))

  (func $w_from_i64 (param $x i64) (result i32)
    (local $p i32) (local $mag i64) (local $n i32)
    (local.set $p (call $w_new (i32.const 3)))
    (if (i64.eqz (local.get $x)) (then (return (local.get $p))))
    (if (i64.lt_s (local.get $x) (i64.const 0))
      (then (call $w_set_sign (local.get $p) (i32.const -1)) (local.set $mag (i64.add (i64.sub (i64.const 0) (i64.add (local.get $x) (i64.const 1))) (i64.const 1))))
      (else (call $w_set_sign (local.get $p) (i32.const 1)) (local.set $mag (local.get $x))))
    (local.set $n (i32.const 0))
    (block $done (loop $again
      (br_if $done (i64.eqz (local.get $mag)))
      (call $w_set_limb_internal (local.get $p) (local.get $n) (i32.wrap_i64 (i64.and (local.get $mag) (global.get $MASK))))
      (local.set $mag (i64.shr_u (local.get $mag) (i64.const 30)))
      (local.set $n (i32.add (local.get $n) (i32.const 1))) (br $again)))
    (call $w_set_len (local.get $p) (local.get $n)) (local.get $p))

  (func $w_cmp_mag (param $a i32) (param $b i32) (result i32)
    (local $la i32) (local $lb i32) (local $i i32) (local $av i32) (local $bv i32)
    (local.set $la (call $w_len (local.get $a))) (local.set $lb (call $w_len (local.get $b)))
    (if (i32.lt_u (local.get $la) (local.get $lb)) (then (return (i32.const -1))))
    (if (i32.gt_u (local.get $la) (local.get $lb)) (then (return (i32.const 1))))
    (local.set $i (local.get $la))
    (block $eq (loop $again
      (br_if $eq (i32.eqz (local.get $i)))
      (local.set $i (i32.sub (local.get $i) (i32.const 1)))
      (local.set $av (call $w_limb (local.get $a) (local.get $i))) (local.set $bv (call $w_limb (local.get $b) (local.get $i)))
      (if (i32.lt_u (local.get $av) (local.get $bv)) (then (return (i32.const -1))))
      (if (i32.gt_u (local.get $av) (local.get $bv)) (then (return (i32.const 1)))) (br $again)))
    (i32.const 0))

  (func $w_cmp (param $a i32) (param $b i32) (result i32)
    (local $sa i32) (local $sb i32) (local $m i32)
    (local.set $sa (call $w_sign (local.get $a))) (local.set $sb (call $w_sign (local.get $b)))
    (if (i32.lt_s (local.get $sa) (local.get $sb)) (then (return (i32.const -1))))
    (if (i32.gt_s (local.get $sa) (local.get $sb)) (then (return (i32.const 1))))
    (if (i32.eqz (local.get $sa)) (then (return (i32.const 0))))
    (local.set $m (call $w_cmp_mag (local.get $a) (local.get $b)))
    (if (result i32) (i32.eq (local.get $sa) (i32.const 1)) (then (local.get $m)) (else (i32.sub (i32.const 0) (local.get $m)))))

  (func $w_mag_add (param $a i32) (param $b i32) (result i32)
    (local $dst i32) (local $la i32) (local $lb i32) (local $n i32) (local $i i32)
    (local $carry i64) (local $av i64) (local $bv i64) (local $s i64)
    (local.set $la (call $w_len (local.get $a))) (local.set $lb (call $w_len (local.get $b)))
    (local.set $n (select (local.get $la) (local.get $lb) (i32.gt_u (local.get $la) (local.get $lb))))
    (local.set $dst (call $w_new (i32.add (local.get $n) (i32.const 1))))
    (local.set $i (i32.const 0)) (local.set $carry (i64.const 0))
    (block $done (loop $again
      (br_if $done (i32.ge_u (local.get $i) (local.get $n)))
      (local.set $av (if (result i64) (i32.lt_u (local.get $i) (local.get $la)) (then (i64.extend_i32_u (call $w_limb (local.get $a) (local.get $i)))) (else (i64.const 0))))
      (local.set $bv (if (result i64) (i32.lt_u (local.get $i) (local.get $lb)) (then (i64.extend_i32_u (call $w_limb (local.get $b) (local.get $i)))) (else (i64.const 0))))
      (local.set $s (i64.add (i64.add (local.get $av) (local.get $bv)) (local.get $carry)))
      (call $w_set_limb_internal (local.get $dst) (local.get $i) (i32.wrap_i64 (i64.and (local.get $s) (global.get $MASK))))
      (local.set $carry (i64.shr_u (local.get $s) (i64.const 30))) (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $again)))
    (if (i64.ne (local.get $carry) (i64.const 0))
      (then (call $w_set_limb_internal (local.get $dst) (local.get $n) (i32.wrap_i64 (local.get $carry))) (local.set $n (i32.add (local.get $n) (i32.const 1)))))
    (call $w_set_len (local.get $dst) (local.get $n)) (call $w_set_sign (local.get $dst) (if (result i32) (i32.eqz (local.get $n)) (then (i32.const 0)) (else (i32.const 1))))
    (local.get $dst))

  (func $w_mag_sub (param $a i32) (param $b i32) (result i32)
    (local $dst i32) (local $na i32) (local $nb i32) (local $i i32)
    (local $borrow i64) (local $av i64) (local $bv i64) (local $v i64)
    (if (i32.lt_s (call $w_cmp_mag (local.get $a) (local.get $b)) (i32.const 0)) (then unreachable))
    (local.set $na (call $w_len (local.get $a))) (local.set $nb (call $w_len (local.get $b)))
    (local.set $dst (call $w_new (i32.add (local.get $na) (i32.const 1))))
    (local.set $i (i32.const 0)) (local.set $borrow (i64.const 0))
    (block $done (loop $again
      (br_if $done (i32.ge_u (local.get $i) (local.get $na)))
      (local.set $av (i64.extend_i32_u (call $w_limb (local.get $a) (local.get $i))))
      (local.set $bv (if (result i64) (i32.lt_u (local.get $i) (local.get $nb)) (then (i64.extend_i32_u (call $w_limb (local.get $b) (local.get $i)))) (else (i64.const 0))))
      (local.set $v (i64.sub (i64.sub (local.get $av) (local.get $bv)) (local.get $borrow)))
      (if (i64.lt_s (local.get $v) (i64.const 0)) (then (local.set $v (i64.add (local.get $v) (global.get $BASE))) (local.set $borrow (i64.const 1))) (else (local.set $borrow (i64.const 0))))
      (call $w_set_limb_internal (local.get $dst) (local.get $i) (i32.wrap_i64 (local.get $v)))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $again)))
    (call $w_set_len (local.get $dst) (local.get $na)) (call $w_set_sign (local.get $dst) (i32.const 1)) (call $w_normalize (local.get $dst))
    (local.get $dst))

  (func $w_abs_diff (param $a i32) (param $b i32) (result i32)
    (local $sa i32) (local $sb i32) (local $m i32) (local $dst i32)
    (local.set $sa (call $w_sign (local.get $a))) (local.set $sb (call $w_sign (local.get $b)))
    (if (i32.eqz (local.get $sa)) (then (local.set $dst (call $w_mag_add (local.get $a) (local.get $b))) (return (local.get $dst))))
    (if (i32.eqz (local.get $sb)) (then (local.set $dst (call $w_mag_add (local.get $a) (local.get $b))) (return (local.get $dst))))
    (if (i32.ne (local.get $sa) (local.get $sb)) (then (return (call $w_mag_add (local.get $a) (local.get $b)))))
    (local.set $m (call $w_cmp_mag (local.get $a) (local.get $b)))
    (if (result i32) (i32.ge_s (local.get $m) (i32.const 0)) (then (call $w_mag_sub (local.get $a) (local.get $b))) (else (call $w_mag_sub (local.get $b) (local.get $a)))))

  (func $w_mag_to_saved (param $w i32) (param $dst i32)
    (local $i i32) (local $bit i32) (local $v i32)
    (call $copy_r (local.get $dst) (global.get $M)) ;; M representa cero módulo M.
    (local.set $i (call $w_len (local.get $w)))
    (block $done (loop $limbs
      (br_if $done (i32.eqz (local.get $i)))
      (local.set $i (i32.sub (local.get $i) (i32.const 1)))
      (local.set $v (call $w_limb (local.get $w) (local.get $i)))
      (local.set $bit (i32.const 29))
      (block $bd (loop $bits
        (br_if $bd (i32.lt_s (local.get $bit) (i32.const 0)))
        (call $r_mul_small (local.get $dst) (local.get $dst) (i32.const 2))
        (if (i32.ne (i32.and (i32.shr_u (local.get $v) (local.get $bit)) (i32.const 1)) (i32.const 0))
          (then (call $r_add_small (local.get $dst) (local.get $dst) (i32.const 1))))
        (local.set $bit (i32.sub (local.get $bit) (i32.const 1))) (br $bits)))
      (br $limbs))))

  ;; DISCOVERY02: etiqueta histórica errónea; aún no aplicar PATCH02.
  ;; Para ABI i64 la magnitud duplicada cabe exactamente en el anillo M.
  (func $oldDayTag (param $day i32) (param $foundation i32) (param $dst i32)
    (local $d i32)
    (local.set $d (call $w_abs_diff (local.get $day) (local.get $foundation)))
    ;; Cero literal de la etiqueta, NO SAVE(0)=M.
    (if (i32.eqz (call $w_len (local.get $d))) (then (call $zero (local.get $dst)) (return)))
    (call $w_mag_to_saved (local.get $d) (local.get $dst))
    (call $r_mul_small (local.get $dst) (local.get $dst) (i32.const 2)))

  ;; PATCH02: reutilizar oldDayTag sin modificarlo.
  (func $day_count_wide (param $day i32) (param $foundation i32) (param $dst i32)
    (local $cmpv i32)
    (local.set $cmpv (call $w_cmp (local.get $day) (local.get $foundation)))
    (call $oldDayTag (local.get $day) (local.get $foundation) (local.get $dst))
    (if (i32.eqz (local.get $cmpv))
      (then (call $r_from_u64 (local.get $dst) (i64.const 1)) (return)))
    (if (i32.gt_s (local.get $cmpv) (i32.const 0))
      (then (call $r_add_small (local.get $dst) (local.get $dst) (i32.const 1)))))

  ;; DISCOVERY03: distancia histórica entre las etiquetas ya corregidas.
  ;; Las etiquetas i64 caben en M; la resta de magnitudes conserva cero literal.
  (func $oldDistance (param $ctag i32) (param $ttag i32) (param $dst i32)
    (if (i32.ge_s (call $cmp (local.get $ctag) (local.get $ttag)) (i32.const 0))
      (then (call $sub (local.get $dst) (local.get $ctag) (local.get $ttag)))
      (else (call $sub (local.get $dst) (local.get $ttag) (local.get $ctag)))))

  ;; PATCH03: conservar oldDistance como legado invocable y validar su resultado.
  ;; Se compara con |t-c|. COUNT(5) sirve de espacio temporal porque el sentido se escribe después.
  ;; No usar TMP7: SAVE/DIVMOD lo utiliza internamente.
  (func $patchedDistance (param $c i32) (param $t i32) (param $dst i32)
    (local $chronological i32)
    (call $oldDistance (call $count (i32.const 1)) (call $count (i32.const 2)) (local.get $dst))
    (local.set $chronological (call $w_abs_diff (local.get $t) (local.get $c)))
    (call $w_mag_to_saved (local.get $chronological) (call $count (i32.const 5)))
    (if (i32.ne (call $cmp (local.get $dst) (call $count (i32.const 5))) (i32.const 0))
      (then (call $copy_r (local.get $dst) (call $count (i32.const 5)))))
    (call $r_add_small (local.get $dst) (local.get $dst) (i32.const 1)))

  (func $work_counts_wide (param $c i32) (param $t i32)
    (local $f i32) (local $cmpct i32)
    (local.set $f (call $w_from_i64 (i64.const -15055671)))
    (call $day_count_wide (local.get $c) (local.get $f) (call $count (i32.const 1)))
    (call $day_count_wide (local.get $t) (local.get $f) (call $count (i32.const 2)))
    (call $patchedDistance (local.get $c) (local.get $t) (call $count (i32.const 3)))
    (call $r_add (call $count (i32.const 4)) (call $count (i32.const 1)) (call $count (i32.const 2)))
    (local.set $cmpct (call $w_cmp (local.get $t) (local.get $c)))
    (call $r_from_u64 (call $count (i32.const 5))
      (if (result i64) (i32.lt_s (local.get $cmpct) (i32.const 0)) (then (i64.const 1)) (else (if (result i64) (i32.eqz (local.get $cmpct)) (then (i64.const 2)) (else (i64.const 3)))))))

  ;; Etapa 54. Contexto de una sola instancia. Los estados, el registro circular
  ;; y las copias de comprobación están entre las tablas y el entero grande.
  ;; Ningún contador decide el resultado, el índice ni la dirección.
  (global $ctx i32 (i32.const 34000))
  (global $pasoGota (mut i32) (i32.const 0))
  (global $registroPiedras (mut i32) (i32.const 0))
  (global $faseArmado (mut i32) (i32.const 0))
  (global $anotar (mut i32) (i32.const 1))
  (func $metrica (param $p i32)
    (i32.store (local.get $p) (i32.add (i32.load (local.get $p)) (i32.const 1))))
  (func $registrar (param $evento i32)
    (local $cursor i32)
    (if (global.get $anotar) (then
      (local.set $cursor (i32.and (i32.load offset=60 (global.get $ctx)) (i32.const 63)))
      (i32.store (i32.add (i32.const 34400) (i32.shl (local.get $cursor) (i32.const 2))) (local.get $evento))
      (call $metrica (i32.const 34060)))))
  ;; La reserva se intenta antes de modificar datos. Una colisión de los
  ;; espacios temporales solo permite reintentar la misma fase ya confirmada.
  (func $reservarPaso (param $nivel i32) (param $fase i32) (result i32)
    (local $p i32)
    (local.set $p (i32.add (i32.const 34096) (i32.shl (local.get $nivel) (i32.const 2))))
    (if (i32.load (local.get $p)) (then (return (i32.const 0))))
    (i32.store (local.get $p) (i32.add (local.get $fase) (i32.const 1)))
    (i32.const 1))
  (func $recuperarPaso (param $nivel i32) (param $fase i32) (param $marca i32)
    (if (i32.ne (global.get $W_HEAP) (local.get $marca)) (then unreachable))
    (call $metrica (i32.const 34056))
    (call $registrar (i32.add (i32.const 9000) (local.get $fase))))
  (func $revisarResiduo (param $p i32)
    (if (i32.gt_u (i32.sub (call $len (local.get $p)) (i32.const 1)) (i32.const 4)) (then unreachable))
    (if (i32.gt_s (call $cmp (local.get $p) (global.get $M)) (i32.const 0)) (then unreachable))
    (if (i32.eqz (call $limb (local.get $p) (i32.sub (call $len (local.get $p)) (i32.const 1)))) (then unreachable)))
  (func $gestorPiedras
    (local $k i32)
    (if (i32.eqz (global.get $registroPiedras)) (then
      (call $build_stones)
      (local.set $k (i32.const 230))
      (loop $ver
        (local.set $k (i32.sub (local.get $k) (i32.const 1)))
        (call $revisarResiduo (call $addr (global.get $STONES) (local.get $k)))
        (br_if $ver (local.get $k)))
      (global.set $registroPiedras (i32.const 1)))))
  (func $comprobarVector (param $a i32) (param $b i32) (param $n i32)
    (loop $otra
      (local.set $n (i32.sub (local.get $n) (i32.const 4)))
      (if (i32.ne (i32.load (i32.add (local.get $a) (local.get $n)))
                  (i32.load (i32.add (local.get $b) (local.get $n)))) (then unreachable))
      (br_if $otra (local.get $n))))
  (func $adaptarGota (param $i i32)
    (local $p i32)
    (if (i32.gt_u (i32.sub (local.get $i) (i32.const 1)) (i32.const 45)) (then unreachable))
    (local.set $p (call $drop (local.get $i)))
    (global.set $pasoGota (local.get $i))
    (call $build_visible)
    (call $revisarResiduo (local.get $p))
    (call $copy_r (i32.const 34752) (local.get $p))
    ;; Todos los predecesores están antes de i. Recalcular sin leer la candidata.
    (call $build_visible)
    (if (call $cmp (local.get $p) (i32.const 34752)) (then unreachable))
    (call $copy_r (local.get $p) (i32.const 34752))
    (call $apply_drops)
    (global.set $pasoGota (i32.const 0)))
  (func $sauceWithScars (param $c i32) (param $t i32)
    (local $pc i32) (local $i i32) (local $j i32) (local $mark i32) (local $saldo i32) (local $antes i32)
    (local.set $mark (global.get $W_HEAP))
    (local.set $saldo (i32.const 2))
    (i32.store offset=64 (global.get $ctx) (local.get $c))
    (i32.store offset=68 (global.get $ctx) (local.get $t))
    (call $metrica (i32.const 34032))
    (loop $despacharSalsa
      (i32.store offset=72 (global.get $ctx) (local.get $pc))
      (call $registrar (i32.add (i32.const 1000) (local.get $pc)))
      (if (i32.eqz (local.get $pc)) (then
        (call $init_m)
        (call $work_counts_wide (local.get $c) (local.get $t))
        (local.set $j (i32.const 5))
        (loop $cuentas
          (call $revisarResiduo (call $count (local.get $j)))
          (local.set $j (i32.sub (local.get $j) (i32.const 1)))
          (br_if $cuentas (local.get $j)))
        (local.set $pc (i32.const 10)) (br $despacharSalsa)))
      (if (i32.eq (local.get $pc) (i32.const 10)) (then
        (call $gestorPiedras)
        (local.set $pc (i32.const 20)) (br $despacharSalsa)))
      (if (i32.eq (local.get $pc) (i32.const 20)) (then
        (call $build_hidden)
        (local.set $j (i32.const 7))
        (loop $ocultas
          (call $revisarResiduo (call $hidden_patch (local.get $j)))
          (local.set $j (i32.sub (local.get $j) (i32.const 1)))
          (br_if $ocultas (local.get $j)))
        (call $initial_bowls)
        (local.set $i (i32.const 1))
        (local.set $pc (i32.const 30)) (br $despacharSalsa)))
      (if (i32.eq (local.get $pc) (i32.const 30)) (then
        (if (i32.gt_u (local.get $i) (i32.const 46)) (then
          (local.set $pc (i32.const 40)) (br $despacharSalsa)))
        (i32.store offset=76 (global.get $ctx) (local.get $i))
        (local.set $antes (global.get $W_HEAP))
        (if (i32.eqz (call $reservarPaso (i32.const 1) (local.get $i))) (then
          (if (i32.eqz (local.get $saldo)) (then unreachable))
          (local.set $saldo (i32.sub (local.get $saldo) (i32.const 1)))
          (call $recuperarPaso (i32.const 1) (local.get $i) (local.get $antes))
          (br $despacharSalsa)))
        (call $adaptarGota (local.get $i))
        (i32.store (i32.const 34100) (i32.const 0))
        (call $metrica (i32.const 34036))
        (local.set $i (i32.add (local.get $i) (i32.const 1)))
        (br $despacharSalsa)))
      (if (i32.eq (local.get $pc) (i32.const 40)) (then
        (if (i32.eqz (global.get $order46Ready)) (then unreachable))
        (memory.copy (i32.const 34816) (global.get $ORDER46) (i32.const 24))
        (call $post_stir12)
        (local.set $pc (i32.const 50)) (br $despacharSalsa)))
      (if (i32.ne (local.get $pc) (i32.const 50)) (then unreachable))
      (call $comprobarVector (i32.const 34816) (global.get $ORDER46) (i32.const 24))
      (global.set $W_HEAP (local.get $mark))))
  (func $sauce_wide (param $c i32) (param $t i32)
    (call $sauceWithScars (local.get $c) (local.get $t)))

  ;; Caché exacta para los primeros 512 pasos de cada lado. La magnitud
  ;; se lee sin el signo del índice, pues el lado lo fija signStep.
  ;; Fuera de ese dominio se conserva la llamada amplia sin truncamiento.
  (func $puertaConCache (param $m i32) (param $lado i32) (result i32)
    (local $n i32) (local $p i32) (local $r i32)
    (if (i32.ne (call $w_len (local.get $m)) (i32.const 1))
      (then (return (call $gate_gap_wide (local.get $m) (local.get $lado)))))
    (local.set $n (call $w_limb (local.get $m) (i32.const 0)))
    (if (i32.gt_u (i32.sub (local.get $n) (i32.const 1)) (i32.const 511))
      (then (return (call $gate_gap_wide (local.get $m) (local.get $lado)))))
    (if (i32.and (i32.ne (local.get $lado) (i32.const 1)) (i32.ne (local.get $lado) (i32.const -1))) (then unreachable))
    (local.set $p (i32.add (select (i32.const 36000) (i32.const 38048) (i32.gt_s (local.get $lado) (i32.const 0)))
      (i32.shl (i32.sub (local.get $n) (i32.const 1)) (i32.const 2))))
    (local.set $r (i32.load (local.get $p)))
    (if (local.get $r) (then
      (if (i32.gt_u (i32.sub (local.get $r) (i32.const 42)) (i32.const 921)) (then unreachable))
      (call $metrica (i32.const 34040))
      (return (local.get $r))))
    (local.set $r (call $gate_gap_wide (local.get $m) (local.get $lado)))
    (if (i32.gt_u (i32.sub (local.get $r) (i32.const 42)) (i32.const 921)) (then unreachable))
    (i32.store (local.get $p) (local.get $r))
    (call $metrica (i32.const 34044))
    (local.get $r))

  (func $w_copy (param $src i32) (result i32)
    (local $dst i32) (local $i i32) (local $n i32)
    (local.set $n (call $w_len (local.get $src)))
    (local.set $dst (call $w_new (i32.add (local.get $n) (i32.const 1))))
    (call $w_set_sign (local.get $dst) (call $w_sign (local.get $src))) (call $w_set_len (local.get $dst) (local.get $n))
    (local.set $i (i32.const 0))
    (block $done (loop $again
      (br_if $done (i32.ge_u (local.get $i) (local.get $n)))
      (call $w_set_limb_internal (local.get $dst) (local.get $i) (call $w_limb (local.get $src) (local.get $i)))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $again)))
    (local.get $dst))

  (func $w_add_signed (param $a i32) (param $b i32) (result i32)
    (local $sa i32) (local $sb i32) (local $m i32) (local $dst i32)
    (local.set $sa (call $w_sign (local.get $a))) (local.set $sb (call $w_sign (local.get $b)))
    (if (i32.eqz (local.get $sa)) (then (return (call $w_copy (local.get $b)))))
    (if (i32.eqz (local.get $sb)) (then (return (call $w_copy (local.get $a)))))
    (if (i32.eq (local.get $sa) (local.get $sb))
      (then
        (local.set $dst (call $w_mag_add (local.get $a) (local.get $b)))
        (call $w_set_sign (local.get $dst) (local.get $sa)) (return (local.get $dst))))
    (local.set $m (call $w_cmp_mag (local.get $a) (local.get $b)))
    (if (i32.eqz (local.get $m)) (then (return (call $w_new (i32.const 1)))))
    (if (i32.gt_s (local.get $m) (i32.const 0))
      (then (local.set $dst (call $w_mag_sub (local.get $a) (local.get $b))) (call $w_set_sign (local.get $dst) (local.get $sa)))
      (else (local.set $dst (call $w_mag_sub (local.get $b) (local.get $a))) (call $w_set_sign (local.get $dst) (local.get $sb))))
    (local.get $dst))

  ;; PATCH13. La unidad cabe directamente. SAVE reutilizaría TMP5 y TMP6.
  (func $ring_step_residue (param $x i32) (param $step i32)
    (if (i32.eq (local.get $step) (i32.const 1))
      (then
        (if (i32.eqz (call $cmp (local.get $x) (global.get $M)))
          (then (call $from_u64 (local.get $x) (i64.const 1)))
          (else (call $r_add_small (local.get $x) (local.get $x) (i32.const 1)))))
      (else
        (call $from_u64 (global.get $TMP7) (i64.const 1))
        (if (i32.eqz (call $cmp (local.get $x) (global.get $TMP7)))
          (then (call $copy_r (local.get $x) (global.get $M)))
          (else (call $sub (local.get $x) (local.get $x) (global.get $TMP7)))))))

  ;; Solo se llega aquí con x aceptado. Si x mod n es cero, el rango es n.
  (func $biasedLegacyPick32 (param $x i32) (param $n i32) (result i32)
    (local $rr i32)
    (local.set $rr (call $r_mod_small (local.get $x) (local.get $n)))
    (if (result i32) (i32.eqz (local.get $rr)) (then (local.get $n)) (else (local.get $rr))))

  (func $choose_922 (param $first i32) (param $step i32) (result i32)
    (local $rem i32)
    ;; limit = M - (M mod 922).
    (local.set $rem (call $r_mod_small (global.get $M) (i32.const 922)))
    (call $from_u64 (global.get $TMP7) (i64.extend_i32_u (local.get $rem)))
    (call $sub (global.get $TMP6) (global.get $M) (global.get $TMP7))
    (call $copy_r (global.get $TMP5) (local.get $first))
    (block $accept (loop $again
      (br_if $accept (i32.le_s (call $cmp (global.get $TMP5) (global.get $TMP6)) (i32.const 0)))
      (call $ring_step_residue (global.get $TMP5) (local.get $step))
      (br $again)))
    (call $biasedLegacyPick32 (global.get $TMP5) (i32.const 922)))

  ;; PATCH15. La consulta antigua siempre suma la magnitud. Se conserva para el lado positivo.
  (func $oldGateQuestionDay (param $f i32) (param $magnitude i32) (result i32)
    (local $n i32)
    (local.set $n (call $w_copy (local.get $magnitude)))
    (call $w_set_sign (local.get $n) (i32.const 1))
    (call $w_add_signed (local.get $f) (local.get $n)))

  (func $gate_gap_wide (param $magnitude i32) (param $signStep i32) (result i32)
    (local $f i32) (local $signedMag i32) (local $q i32) (local $dir i32) (local $rank i32)
    (if (i32.le_s (local.get $signStep) (i32.const -2)) (then unreachable))
    (if (i32.ge_s (local.get $signStep) (i32.const 2)) (then unreachable))
    (if (i32.eqz (local.get $signStep)) (then unreachable))
    (local.set $f (call $w_from_i64 (i64.const -15055671)))
    ;; Anexo §10. Calcular siempre la consulta antigua y sustituirla solo en el lado negativo.
    (local.set $q (call $oldGateQuestionDay (local.get $f) (local.get $magnitude)))
    (if (i32.lt_s (local.get $signStep) (i32.const 0))
      (then
        (local.set $signedMag (call $w_copy (local.get $magnitude)))
        (call $w_set_sign (local.get $signedMag) (i32.const -1))
        (local.set $q (call $w_add_signed (local.get $f) (local.get $signedMag)))))
    (call $sauce_wide (local.get $f) (local.get $q))
    (local.set $dir (call $ask (i32.const 1) (i32.const 1) (global.get $TMP4)))
    (local.set $rank (call $choose_922 (global.get $TMP4) (local.get $dir)))
    (i32.add (i32.const 41) (local.get $rank)))

  (func $w_assign (param $dst i32) (param $src i32)
    (local $i i32) (local $n i32)
    (local.set $n (call $w_len (local.get $src)))
    (if (i32.gt_u (local.get $n) (call $w_cap (local.get $dst))) (then unreachable))
    (call $w_set_sign (local.get $dst) (call $w_sign (local.get $src)))
    (call $w_set_len (local.get $dst) (local.get $n))
    (local.set $i (i32.const 0))
    (block $done (loop $again
      (br_if $done (i32.ge_u (local.get $i) (local.get $n)))
      (call $w_set_limb_internal (local.get $dst) (local.get $i) (call $w_limb (local.get $src) (local.get $i)))
      (local.set $i (i32.add (local.get $i) (i32.const 1)))
      (br $again))))

  (func $w_add_small_signed_inplace (param $p i32) (param $delta i32)
    (local $s i32) (local $ds i32) (local $mag i32) (local $n i32)
    (local $i i32) (local $v i64) (local $borrow i32)
    (if (i32.eqz (local.get $delta)) (then (return)))
    (local.set $ds (if (result i32) (i32.gt_s (local.get $delta) (i32.const 0)) (then (i32.const 1)) (else (i32.const -1))))
    (local.set $mag (if (result i32) (i32.gt_s (local.get $delta) (i32.const 0)) (then (local.get $delta)) (else (i32.sub (i32.const 0) (local.get $delta)))))
    (local.set $s (call $w_sign (local.get $p)))
    (local.set $n (call $w_len (local.get $p)))
    (if (i32.eqz (local.get $s))
      (then
        (call $w_set_sign (local.get $p) (local.get $ds))
        (call $w_set_len (local.get $p) (i32.const 1))
        (call $w_set_limb_internal (local.get $p) (i32.const 0) (local.get $mag))
        (return)))
    (if (i32.eq (local.get $s) (local.get $ds))
      (then
        (local.set $i (i32.const 0))
        (local.set $v (i64.extend_i32_u (local.get $mag)))
        (block $addDone (loop $addLoop
          (br_if $addDone (i64.eqz (local.get $v)))
          (if (i32.ge_u (local.get $i) (local.get $n))
            (then
              (if (i32.ge_u (local.get $i) (call $w_cap (local.get $p))) (then unreachable))
              (call $w_set_limb_internal (local.get $p) (local.get $i) (i32.const 0))
              (local.set $n (i32.add (local.get $n) (i32.const 1)))
              (call $w_set_len (local.get $p) (local.get $n))))
          (local.set $v (i64.add (local.get $v) (i64.extend_i32_u (call $w_limb (local.get $p) (local.get $i)))))
          (call $w_set_limb_internal (local.get $p) (local.get $i) (i32.wrap_i64 (i64.and (local.get $v) (i64.const 1073741823))))
          (local.set $v (i64.shr_u (local.get $v) (i64.const 30)))
          (local.set $i (i32.add (local.get $i) (i32.const 1)))
          (br $addLoop)))
        (return)))
    ;; Los signos son opuestos: se resta un entero pequeño a la magnitud.
    (if (i32.gt_u (local.get $n) (i32.const 1))
      (then
        (local.set $v (i64.sub (i64.extend_i32_u (call $w_limb (local.get $p) (i32.const 0))) (i64.extend_i32_u (local.get $mag))))
        (if (i64.lt_s (local.get $v) (i64.const 0))
          (then
            (local.set $v (i64.add (local.get $v) (i64.const 1073741824)))
            (local.set $borrow (i32.const 1)))
          (else (local.set $borrow (i32.const 0))))
        (call $w_set_limb_internal (local.get $p) (i32.const 0) (i32.wrap_i64 (local.get $v)))
        (local.set $i (i32.const 1))
        (block $borrowDone (loop $borrowLoop
          (br_if $borrowDone (i32.eqz (local.get $borrow)))
          (local.set $v (i64.sub (i64.extend_i32_u (call $w_limb (local.get $p) (local.get $i))) (i64.const 1)))
          (if (i64.lt_s (local.get $v) (i64.const 0))
            (then (call $w_set_limb_internal (local.get $p) (local.get $i) (i32.const 1073741823)))
            (else (call $w_set_limb_internal (local.get $p) (local.get $i) (i32.wrap_i64 (local.get $v))) (local.set $borrow (i32.const 0))))
          (local.set $i (i32.add (local.get $i) (i32.const 1)))
          (br $borrowLoop)))
        (call $w_normalize (local.get $p))
        (return)))
    ;; Magnitud de un solo miembro.
    (local.set $i (call $w_limb (local.get $p) (i32.const 0)))
    (if (i32.gt_u (local.get $i) (local.get $mag))
      (then (call $w_set_limb_internal (local.get $p) (i32.const 0) (i32.sub (local.get $i) (local.get $mag))) (return)))
    (if (i32.eq (local.get $i) (local.get $mag))
      (then (call $w_set_len (local.get $p) (i32.const 0)) (call $w_set_sign (local.get $p) (i32.const 0)) (return)))
    (call $w_set_limb_internal (local.get $p) (i32.const 0) (i32.sub (local.get $mag) (local.get $i)))
    (call $w_set_sign (local.get $p) (local.get $ds)))

  (func $gate_gap_owned (param $magnitude i32) (param $signStep i32) (result i32)
    (local $mark i32) (local $gap i32)
    (local.set $mark (global.get $W_HEAP))
    (local.set $gap (call $puertaConCache (local.get $magnitude) (local.get $signStep)))
    (global.set $W_HEAP (local.get $mark))
    (local.get $gap))

  (func $forward_gap_for_index (param $idx i32) (result i32)
    (local $mark i32) (local $tmp i32) (local $gap i32)
    (if (i32.lt_s (call $w_sign (local.get $idx)) (i32.const 0))
      (then (return (call $gate_gap_owned (local.get $idx) (i32.const -1)))))
    (local.set $mark (global.get $W_HEAP))
    (local.set $tmp (call $w_copy (local.get $idx)))
    (call $w_add_small_signed_inplace (local.get $tmp) (i32.const 1))
    (local.set $gap (call $puertaConCache (local.get $tmp) (i32.const 1)))
    (global.set $W_HEAP (local.get $mark))
    (local.get $gap))

  (func $backward_gap_for_index (param $idx i32) (result i32)
    (local $mark i32) (local $tmp i32) (local $gap i32)
    (if (i32.gt_s (call $w_sign (local.get $idx)) (i32.const 0))
      (then (return (call $gate_gap_owned (local.get $idx) (i32.const 1)))))
    (local.set $mark (global.get $W_HEAP))
    (local.set $tmp (call $w_copy (local.get $idx)))
    (call $w_add_small_signed_inplace (local.get $tmp) (i32.const -1))
    (local.set $gap (call $puertaConCache (local.get $tmp) (i32.const -1)))
    (global.set $W_HEAP (local.get $mark))
    (local.get $gap))

  (func $choose_small_n (param $first i32) (param $step i32) (param $n i32) (result i32)
    (local $rem i32)
    (if (i32.le_u (local.get $n) (i32.const 0)) (then unreachable))
    (local.set $rem (call $r_mod_small (global.get $M) (local.get $n)))
    (call $copy_r (global.get $TMP6) (global.get $M))
    (if (i32.ne (local.get $rem) (i32.const 0))
      (then
        (call $from_u64 (global.get $TMP7) (i64.extend_i32_u (local.get $rem)))
        (call $sub (global.get $TMP6) (global.get $TMP6) (global.get $TMP7))))
    (call $copy_r (global.get $TMP5) (local.get $first))
    (block $accept (loop $again
      (br_if $accept (i32.le_s (call $cmp (global.get $TMP5) (global.get $TMP6)) (i32.const 0)))
      (call $ring_step_residue (global.get $TMP5) (local.get $step))
      (br $again)))
    (call $biasedLegacyPick32 (global.get $TMP5) (local.get $n)))

  (func $year_new (param $number i32) (param $openIdx i32) (param $closeIdx i32) (param $openDay i32) (param $closeDay i32) (result i32)
    (local $r i32)
    (local.set $r (call $w_alloc (i32.const 20)))
    (i32.store (local.get $r) (local.get $number))
    (i32.store offset=4 (local.get $r) (local.get $openIdx))
    (i32.store offset=8 (local.get $r) (local.get $closeIdx))
    (i32.store offset=12 (local.get $r) (local.get $openDay))
    (i32.store offset=16 (local.get $r) (local.get $closeDay))
    (local.get $r))

  (func $year_number (param $r i32) (result i32) (i32.load (local.get $r)))

  (func $year_open_idx (param $r i32) (result i32) (i32.load offset=4 (local.get $r)))

  (func $year_close_idx (param $r i32) (result i32) (i32.load offset=8 (local.get $r)))

  (func $year_open_day (param $r i32) (result i32) (i32.load offset=12 (local.get $r)))

  (func $year_close_day (param $r i32) (result i32) (i32.load offset=16 (local.get $r)))

  (func $year_interval_contains (param $year i32) (param $target i32) (result i32)
    (i32.and
      (i32.lt_s (call $w_cmp (call $year_open_day (local.get $year)) (local.get $target)) (i32.const 0))
      (i32.ge_s (call $w_cmp (call $year_close_day (local.get $year)) (local.get $target)) (i32.const 0))))

  ;; PATCH16. La regla antigua admite tres longitudes de más. Se mantiene
  ;; intacta y el filtro posterior las rechaza antes de contar u ordenar.
  (global $LEGACY_YEAR_MAX i32 (i32.const 5781))
  (func $legacyYearTooLong (param $length i32) (result i32)
    (i32.gt_u (local.get $length) (global.get $LEGACY_YEAR_MAX)))
  (global $REAL_YEAR_MAX_PATCH i32 (i32.const 5778))
  (func $rejectYearAfterLegacy (param $length i32) (result i32)
    (if (call $legacyYearTooLong (local.get $length)) (then (return (i32.const 1))))
    (i32.gt_u (local.get $length) (global.get $REAL_YEAR_MAX_PATCH)))

  (func $next_year_wide (param $cDay i32) (param $known i32) (result i32)
    (local $openIdx i32) (local $openDay i32) (local $idx i32) (local $day i32)
    (local $length i32) (local $steps i32) (local $gap i32) (local $countc i32)
    (local $dir i32) (local $rank i32) (local $number i32) (local $candidates i32)
    (local $chosenIdx i32) (local $chosenDay i32)
    (local.set $openIdx (call $w_copy (call $year_close_idx (local.get $known))))
    (local.set $openDay (call $w_copy (call $year_close_day (local.get $known))))
    (local.set $idx (call $w_copy (local.get $openIdx)))
    (local.set $day (call $w_copy (local.get $openDay)))
    (local.set $candidates (call $w_alloc (i32.const 3840)))
    (local.set $length (i32.const 0))
    (local.set $steps (i32.const 0))
    (local.set $countc (i32.const 0))
    (block $countDone (loop $countLoop
      (local.set $gap (call $forward_gap_for_index (local.get $idx)))
      (call $w_add_small_signed_inplace (local.get $idx) (i32.const 1))
      (call $w_add_small_signed_inplace (local.get $day) (local.get $gap))
      (local.set $length (i32.add (local.get $length) (local.get $gap)))
      (local.set $steps (i32.add (local.get $steps) (i32.const 1)))
      (br_if $countDone (call $rejectYearAfterLegacy (local.get $length)))
      (if (i32.and (i32.ge_u (local.get $steps) (i32.const 6)) (i32.ge_u (local.get $length) (i32.const 252)))
        (then
          (if (i32.ge_u (local.get $countc) (i32.const 320)) (then unreachable))
          (call $gate_table_store (local.get $candidates) (local.get $countc) (local.get $idx) (local.get $day) (local.get $length))
          (local.set $countc (i32.add (local.get $countc) (i32.const 1)))))
      (br $countLoop)))
    (if (i32.eqz (local.get $countc)) (then unreachable))
    (call $sauce_wide (local.get $cDay) (local.get $openDay))
    (local.set $dir (call $ask (i32.const 1) (i32.const 11) (global.get $TMP4)))
    (local.set $rank (call $choose_small_n (global.get $TMP4) (local.get $dir) (local.get $countc)))
    (local.set $chosenIdx (call $gate_table_idx (local.get $candidates) (i32.sub (local.get $rank) (i32.const 1))))
    (local.set $chosenDay (call $gate_table_day (local.get $candidates) (i32.sub (local.get $rank) (i32.const 1))))
    (local.set $number (call $w_copy (call $year_number (local.get $known))))
    (call $w_add_small_signed_inplace (local.get $number) (i32.const 1))
    (call $year_new
      (local.get $number)
      (local.get $openIdx)
      (call $w_copy (local.get $chosenIdx))
      (local.get $openDay)
      (call $w_copy (local.get $chosenDay))))

  (func $previous_year_wide (param $cDay i32) (param $known i32) (result i32)
    (local $closeIdx i32) (local $closeDay i32) (local $idx i32) (local $day i32)
    (local $length i32) (local $steps i32) (local $gap i32) (local $countc i32)
    (local $dir i32) (local $rank i32) (local $number i32) (local $candidates i32)
    (local $chosenIdx i32) (local $chosenDay i32)
    (local.set $closeIdx (call $w_copy (call $year_open_idx (local.get $known))))
    (local.set $closeDay (call $w_copy (call $year_open_day (local.get $known))))
    (local.set $idx (call $w_copy (local.get $closeIdx)))
    (local.set $day (call $w_copy (local.get $closeDay)))
    (local.set $candidates (call $w_alloc (i32.const 3840)))
    (local.set $length (i32.const 0))
    (local.set $steps (i32.const 0))
    (local.set $countc (i32.const 0))
    (block $countDone (loop $countLoop
      (local.set $gap (call $backward_gap_for_index (local.get $idx)))
      (call $w_add_small_signed_inplace (local.get $idx) (i32.const -1))
      (call $w_add_small_signed_inplace (local.get $day) (i32.sub (i32.const 0) (local.get $gap)))
      (local.set $length (i32.add (local.get $length) (local.get $gap)))
      (local.set $steps (i32.add (local.get $steps) (i32.const 1)))
      (br_if $countDone (call $rejectYearAfterLegacy (local.get $length)))
      (if (i32.and (i32.ge_u (local.get $steps) (i32.const 6)) (i32.ge_u (local.get $length) (i32.const 252)))
        (then
          (if (i32.ge_u (local.get $countc) (i32.const 320)) (then unreachable))
          (call $gate_table_store (local.get $candidates) (local.get $countc) (local.get $idx) (local.get $day) (local.get $length))
          (local.set $countc (i32.add (local.get $countc) (i32.const 1)))))
      (br $countLoop)))
    (if (i32.eqz (local.get $countc)) (then unreachable))
    (call $sauce_wide (local.get $cDay) (local.get $closeDay))
    (local.set $dir (call $ask (i32.const 1) (i32.const 12) (global.get $TMP4)))
    (local.set $rank (call $choose_small_n (global.get $TMP4) (local.get $dir) (local.get $countc)))
    (local.set $chosenIdx (call $gate_table_idx (local.get $candidates) (i32.sub (local.get $rank) (i32.const 1))))
    (local.set $chosenDay (call $gate_table_day (local.get $candidates) (i32.sub (local.get $rank) (i32.const 1))))
    (local.set $number (call $w_copy (call $year_number (local.get $known))))
    (call $w_add_small_signed_inplace (local.get $number) (i32.const -1))
    (call $year_new
      (local.get $number)
      (call $w_copy (local.get $chosenIdx))
      (local.get $closeIdx)
      (call $w_copy (local.get $chosenDay))
      (local.get $closeDay)))

  (func $w_diff_small_owned (param $a i32) (param $b i32) (result i32)
    (local $mark i32) (local $d i32) (local $r i32)
    (local.set $mark (global.get $W_HEAP))
    (local.set $d (call $w_abs_diff (local.get $a) (local.get $b)))
    (if (i32.gt_u (call $w_len (local.get $d)) (i32.const 1)) (then unreachable))
    (local.set $r (if (result i32) (i32.eqz (call $w_len (local.get $d))) (then (i32.const 0)) (else (call $w_limb (local.get $d) (i32.const 0)))))
    (global.set $W_HEAP (local.get $mark))
    (local.get $r))

  (func $gate_at_or_before_wide (param $targetDay i32) (result i32)
    (local $pair i32) (local $idx i32) (local $day i32) (local $foundation i32)
    (local $cap i32) (local $gap i32)
    (local.set $cap (i32.add (call $w_len (local.get $targetDay)) (i32.const 8)))
    (local.set $idx (call $w_new (local.get $cap)))
    (local.set $day (call $w_new (local.get $cap)))
    (local.set $foundation (call $w_from_i64 (i64.const -15055671)))
    (call $w_assign (local.get $day) (local.get $foundation))
    (if (i32.ge_s (call $w_cmp (local.get $targetDay) (local.get $foundation)) (i32.const 0))
      (then
        (block $doneForward (loop $forward
          (local.set $gap (call $forward_gap_for_index (local.get $idx)))
          (call $w_add_small_signed_inplace (local.get $day) (local.get $gap))
          (if (i32.gt_s (call $w_cmp (local.get $day) (local.get $targetDay)) (i32.const 0))
            (then
              (call $w_add_small_signed_inplace (local.get $day) (i32.sub (i32.const 0) (local.get $gap)))
              (br $doneForward)))
          (call $w_add_small_signed_inplace (local.get $idx) (i32.const 1))
          (br $forward))))
      (else
        (block $doneBackward (loop $backward
          (br_if $doneBackward (i32.le_s (call $w_cmp (local.get $day) (local.get $targetDay)) (i32.const 0)))
          (local.set $gap (call $backward_gap_for_index (local.get $idx)))
          (call $w_add_small_signed_inplace (local.get $idx) (i32.const -1))
          (call $w_add_small_signed_inplace (local.get $day) (i32.sub (i32.const 0) (local.get $gap)))
          (br $backward)))))
    (local.set $pair (call $w_alloc (i32.const 8)))
    (i32.store (local.get $pair) (local.get $idx))
    (i32.store offset=4 (local.get $pair) (local.get $day))
    (local.get $pair))

  (func $gate_table_store (param $table i32) (param $pos i32) (param $idx i32) (param $day i32) (param $offset i32)
    (local $p i32)
    (local.set $p (i32.add (local.get $table) (i32.mul (local.get $pos) (i32.const 12))))
    (i32.store (local.get $p) (call $w_copy (local.get $idx)))
    (i32.store offset=4 (local.get $p) (call $w_copy (local.get $day)))
    (i32.store offset=8 (local.get $p) (local.get $offset)))

  (func $gate_table_idx (param $table i32) (param $pos i32) (result i32)
    (i32.load (i32.add (local.get $table) (i32.mul (local.get $pos) (i32.const 12)))))

  (func $gate_table_day (param $table i32) (param $pos i32) (result i32)
    (i32.load offset=4 (i32.add (local.get $table) (i32.mul (local.get $pos) (i32.const 12)))))

  (func $gate_table_offset (param $table i32) (param $pos i32) (result i32)
    (i32.load offset=8 (i32.add (local.get $table) (i32.mul (local.get $pos) (i32.const 12)))))

  (func $fill_gate_table_window (param $low i32) (param $high i32) (param $table i32) (result i32)
    (local $foundation i32) (local $idx i32) (local $day i32) (local $gap i32)
    (local $pair i32) (local $n i32) (local $offset i32)
    (local $back i32) (local $backN i32) (local $p i32) (local $prevDay i32)
    (local $curIdx i32) (local $curDay i32)
    (local.set $foundation (call $w_from_i64 (i64.const -15055671)))
    (if
      (i32.and
        (i32.le_s (call $w_cmp (local.get $low) (local.get $foundation)) (i32.const 0))
        (i32.ge_s (call $w_cmp (local.get $high) (local.get $foundation)) (i32.const 0)))
      (then
        (local.set $back (call $w_alloc (i32.const 3840)))
        (local.set $idx (call $w_from_i64 (i64.const 0)))
        (local.set $day (call $w_copy (local.get $foundation)))
        (local.set $backN (i32.const 0))
        (call $gate_table_store (local.get $back) (local.get $backN) (local.get $idx) (local.get $day) (i32.const 0))
        (local.set $backN (i32.add (local.get $backN) (i32.const 1)))
        (block $backDone (loop $backLoop
          (br_if $backDone (i32.le_s (call $w_cmp (local.get $day) (local.get $low)) (i32.const 0)))
          (if (i32.ge_u (local.get $backN) (i32.const 320)) (then unreachable))
          (local.set $gap (call $backward_gap_for_index (local.get $idx)))
          (call $w_add_small_signed_inplace (local.get $idx) (i32.const -1))
          (call $w_add_small_signed_inplace (local.get $day) (i32.sub (i32.const 0) (local.get $gap)))
          (call $gate_table_store (local.get $back) (local.get $backN) (local.get $idx) (local.get $day) (i32.const 0))
          (local.set $backN (i32.add (local.get $backN) (i32.const 1)))
          (br $backLoop)))
        ;; Invertir [Fundación,...,low] para obtener orden ascendente de puertas.
        (local.set $n (i32.const 0))
        (local.set $offset (i32.const 0))
        (local.set $p (local.get $backN))
        (block $reverseDone (loop $reverseLoop
          (br_if $reverseDone (i32.eqz (local.get $p)))
          (local.set $p (i32.sub (local.get $p) (i32.const 1)))
          (local.set $curIdx (call $gate_table_idx (local.get $back) (local.get $p)))
          (local.set $curDay (call $gate_table_day (local.get $back) (local.get $p)))
          (if (i32.ne (local.get $n) (i32.const 0))
            (then (local.set $offset (i32.add (local.get $offset) (call $w_diff_small_owned (local.get $curDay) (local.get $prevDay))))))
          (call $gate_table_store (local.get $table) (local.get $n) (local.get $curIdx) (local.get $curDay) (local.get $offset))
          (local.set $prevDay (local.get $curDay))
          (local.set $n (i32.add (local.get $n) (i32.const 1)))
          (br $reverseLoop)))
        ;; Reanudar desde Fundación sin volver a calcular los intervalos negativos.
        (call $w_assign (local.get $idx) (call $gate_table_idx (local.get $back) (i32.const 0)))
        (call $w_assign (local.get $day) (call $gate_table_day (local.get $back) (i32.const 0)))
        (block $forwardDone (loop $forwardLoop
          (br_if $forwardDone (i32.ge_s (call $w_cmp (local.get $day) (local.get $high)) (i32.const 0)))
          (if (i32.ge_u (local.get $n) (i32.const 320)) (then unreachable))
          (local.set $gap (call $forward_gap_for_index (local.get $idx)))
          (call $w_add_small_signed_inplace (local.get $idx) (i32.const 1))
          (call $w_add_small_signed_inplace (local.get $day) (local.get $gap))
          (local.set $offset (i32.add (local.get $offset) (local.get $gap)))
          (call $gate_table_store (local.get $table) (local.get $n) (local.get $idx) (local.get $day) (local.get $offset))
          (local.set $n (i32.add (local.get $n) (i32.const 1)))
          (br $forwardLoop)))
        (return (local.get $n))))
    ;; Ruta general preexistente para ventanas que no cruzan Fundación.
    (local.set $pair (call $gate_at_or_before_wide (local.get $low)))
    (local.set $idx (i32.load (local.get $pair)))
    (local.set $day (i32.load offset=4 (local.get $pair)))
    (local.set $n (i32.const 0))
    (local.set $offset (i32.const 0))
    (call $gate_table_store (local.get $table) (local.get $n) (local.get $idx) (local.get $day) (local.get $offset))
    (local.set $n (i32.add (local.get $n) (i32.const 1)))
    (block $coverDone (loop $coverLoop
      (br_if $coverDone (i32.ge_s (call $w_cmp (local.get $day) (local.get $high)) (i32.const 0)))
      (if (i32.ge_u (local.get $n) (i32.const 320)) (then unreachable))
      (local.set $gap (call $forward_gap_for_index (local.get $idx)))
      (call $w_add_small_signed_inplace (local.get $idx) (i32.const 1))
      (call $w_add_small_signed_inplace (local.get $day) (local.get $gap))
      (local.set $offset (i32.add (local.get $offset) (local.get $gap)))
      (call $gate_table_store (local.get $table) (local.get $n) (local.get $idx) (local.get $day) (local.get $offset))
      (local.set $n (i32.add (local.get $n) (i32.const 1)))
      (br $coverLoop)))
    (local.get $n))

  ;; Cada registro guarda longitud, apertura y cierre en 13, 9 y 9 bits.
  (func $yearEntry (param $base i32) (param $i i32) (result i32)
    (i32.add (local.get $base) (i32.shl (local.get $i) (i32.const 2))))

  (func $yearLengthAt (param $base i32) (param $i i32) (result i32)
    (i32.shr_u (i32.load (call $yearEntry (local.get $base) (local.get $i))) (i32.const 18)))

  ;; Mezcla estable por longitud. En caso de empate se conserva la entrada izquierda.
  (func $oldStableLengthSort (param $src i32) (param $dst i32) (param $n i32) (result i32)
    (local $span i32) (local $lo i32) (local $mid i32) (local $hi i32)
    (local $i i32) (local $j i32) (local $k i32) (local $left i32) (local $tmp i32)
    (if (i32.gt_u (local.get $n) (i32.const 51040)) (then unreachable))
    (local.set $span (i32.const 1))
    (block $done (loop $pass
      (br_if $done (i32.ge_u (local.get $span) (local.get $n)))
      (local.set $lo (i32.const 0))
      (block $endPass (loop $pair
        (br_if $endPass (i32.ge_u (local.get $lo) (local.get $n)))
        (local.set $mid (i32.add (local.get $lo) (local.get $span)))
        (if (i32.gt_u (local.get $mid) (local.get $n)) (then (local.set $mid (local.get $n))))
        (local.set $hi (i32.add (local.get $mid) (local.get $span)))
        (if (i32.gt_u (local.get $hi) (local.get $n)) (then (local.set $hi (local.get $n))))
        (local.set $i (local.get $lo)) (local.set $j (local.get $mid)) (local.set $k (local.get $lo))
        (block $merged (loop $merge
          (br_if $merged (i32.ge_u (local.get $k) (local.get $hi)))
          (local.set $left (i32.ge_u (local.get $j) (local.get $hi)))
          (if (i32.and (i32.lt_u (local.get $i) (local.get $mid)) (i32.lt_u (local.get $j) (local.get $hi)))
            (then (local.set $left (i32.le_u (call $yearLengthAt (local.get $src) (local.get $i))
                                            (call $yearLengthAt (local.get $src) (local.get $j))))))
          (if (local.get $left)
            (then (local.set $tmp (local.get $i)) (local.set $i (i32.add (local.get $i) (i32.const 1))))
            (else (local.set $tmp (local.get $j)) (local.set $j (i32.add (local.get $j) (i32.const 1)))))
          (i32.store (call $yearEntry (local.get $dst) (local.get $k))
                     (i32.load (call $yearEntry (local.get $src) (local.get $tmp))))
          (local.set $k (i32.add (local.get $k) (i32.const 1))) (br $merge)))
        (local.set $lo (local.get $hi)) (br $pair)))
      (local.set $tmp (local.get $src)) (local.set $src (local.get $dst)) (local.set $dst (local.get $tmp))
      (local.set $span (i32.shl (local.get $span) (i32.const 1))) (br $pass)))
    (local.get $src))

  ;; PATCH17. El orden estable anterior mantiene la llegada en cada empate.
  ;; Reordenar solo cada tramo empatado por la puerta inicial, ya cronológica.
  (func $yearOpening (param $word i32) (result i32)
    (i32.and (i32.shr_u (local.get $word) (i32.const 9)) (i32.const 511)))

  (func $patchOpeningRuns (param $base i32) (param $n i32)
    (local $a i32) (local $b i32) (local $i i32) (local $j i32)
    (local $len i32) (local $x i32) (local $prev i32)
    (block $done (loop $runs
      (br_if $done (i32.ge_u (local.get $a) (local.get $n)))
      (local.set $len (call $yearLengthAt (local.get $base) (local.get $a)))
      (local.set $b (i32.add (local.get $a) (i32.const 1)))
      (block $end (loop $scan
        (br_if $end (i32.ge_u (local.get $b) (local.get $n)))
        (br_if $end (i32.ne (call $yearLengthAt (local.get $base) (local.get $b)) (local.get $len)))
        (local.set $b (i32.add (local.get $b) (i32.const 1))) (br $scan)))
      (local.set $i (i32.add (local.get $a) (i32.const 1)))
      (block $sorted (loop $insert
        (br_if $sorted (i32.ge_u (local.get $i) (local.get $b)))
        (local.set $j (local.get $i))
        (local.set $x (i32.load (call $yearEntry (local.get $base) (local.get $j))))
        (block $found (loop $move
          (br_if $found (i32.eq (local.get $j) (local.get $a)))
          (local.set $prev (i32.load (call $yearEntry (local.get $base) (i32.sub (local.get $j) (i32.const 1)))))
          (br_if $found (i32.le_u (call $yearOpening (local.get $prev)) (call $yearOpening (local.get $x))))
          (i32.store (call $yearEntry (local.get $base) (local.get $j)) (local.get $prev))
          (local.set $j (i32.sub (local.get $j) (i32.const 1))) (br $move)))
        (i32.store (call $yearEntry (local.get $base) (local.get $j)) (local.get $x))
        (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $insert)))
      (local.set $a (local.get $b)) (br $runs))))

  (func $year5000_wide (param $cDay i32) (result i32)
    (local $low i32) (local $high i32) (local $pair i32) (local $idx i32) (local $day i32)
    (local $table i32) (local $entries i32) (local $aux i32) (local $cap i32) (local $nGates i32) (local $offset i32) (local $gap i32)
    (local $i i32) (local $j i32) (local $L i32) (local $total i32)
    (local $dir i32) (local $rank i32) (local $bucket i32) (local $mark i32) (local $chosen i32)
    (local $chosenI i32) (local $chosenJ i32) (local $number i32)
    (local.set $low (call $w_copy (local.get $cDay)))
    (local.set $high (call $w_copy (local.get $cDay)))
    (call $w_add_small_signed_inplace (local.get $low) (i32.const -5778))
    (call $w_add_small_signed_inplace (local.get $high) (i32.const 5778))
    (local.set $table (call $w_alloc (i32.const 3840)))
    (local.set $nGates (call $fill_gate_table_window (local.get $low) (local.get $high) (local.get $table)))
    ;; Tabla de 320 puertas como máximo. Dos vectores de 4 bytes por par.
    (if (i32.or (i32.lt_u (local.get $nGates) (i32.const 7)) (i32.gt_u (local.get $nGates) (i32.const 320))) (then unreachable))
    (local.set $mark (global.get $W_HEAP))
    (local.set $cap (i32.shr_u (i32.mul (local.get $nGates) (i32.sub (local.get $nGates) (i32.const 1))) (i32.const 1)))
    (local.set $entries (call $w_alloc (i32.shl (local.get $cap) (i32.const 2))))
    (local.set $total (i32.const 0))
    (local.set $i (i32.const 0))
    (block $countIDone (loop $countILoop
      (br_if $countIDone (i32.ge_u (i32.add (local.get $i) (i32.const 6)) (local.get $nGates)))
      (local.set $j (i32.add (local.get $i) (i32.const 6)))
      (block $countJDone (loop $countJLoop
        (br_if $countJDone (i32.ge_u (local.get $j) (local.get $nGates)))
        (local.set $L (i32.sub (call $gate_table_offset (local.get $table) (local.get $j)) (call $gate_table_offset (local.get $table) (local.get $i))))
        (br_if $countJDone (call $rejectYearAfterLegacy (local.get $L)))
        (if
          (i32.and
            (i32.ge_u (local.get $L) (i32.const 252))
            (i32.and
              (i32.lt_s (call $w_cmp (call $gate_table_day (local.get $table) (local.get $i)) (local.get $cDay)) (i32.const 0))
              (i32.ge_s (call $w_cmp (call $gate_table_day (local.get $table) (local.get $j)) (local.get $cDay)) (i32.const 0))))
          (then
            (local.set $bucket (i32.sub (local.get $L) (i32.const 252)))
            (if (i32.ge_u (local.get $bucket) (i32.const 5527)) (then unreachable))
            (if (i32.ge_u (local.get $total) (local.get $cap)) (then unreachable))
            (i32.store (call $yearEntry (local.get $entries) (local.get $total))
              (i32.or (i32.shl (local.get $L) (i32.const 18))
                (i32.or (i32.shl (local.get $i) (i32.const 9)) (local.get $j))))
            (local.set $total (i32.add (local.get $total) (i32.const 1)))))
        (local.set $j (i32.add (local.get $j) (i32.const 1)))
        (br $countJLoop)))
      (local.set $i (i32.add (local.get $i) (i32.const 1)))
      (br $countILoop)))
    (if (i32.eqz (local.get $total)) (then unreachable))
    (local.set $aux (call $w_alloc (i32.shl (local.get $total) (i32.const 2))))
    (local.set $entries (call $oldStableLengthSort (local.get $entries) (local.get $aux) (local.get $total)))
    (call $patchOpeningRuns (local.get $entries) (local.get $total))
    (call $sauce_wide (local.get $cDay) (local.get $cDay))
    (local.set $dir (call $ask (i32.const 1) (i32.const 10) (global.get $TMP4)))
    (local.set $rank (call $choose_small_n (global.get $TMP4) (local.get $dir) (local.get $total)))
    (if (i32.or (i32.eqz (local.get $rank)) (i32.gt_u (local.get $rank) (local.get $total))) (then unreachable))
    (local.set $chosen (i32.load (call $yearEntry (local.get $entries) (i32.sub (local.get $rank) (i32.const 1)))))
    (local.set $chosenI (call $yearOpening (local.get $chosen)))
    (local.set $chosenJ (i32.and (local.get $chosen) (i32.const 511)))
    (global.set $W_HEAP (local.get $mark))
    (local.set $number (call $w_from_i64 (i64.const 5000)))
    (call $year_new
      (local.get $number)
      (call $w_copy (call $gate_table_idx (local.get $table) (local.get $chosenI)))
      (call $w_copy (call $gate_table_idx (local.get $table) (local.get $chosenJ)))
      (call $w_copy (call $gate_table_day (local.get $table) (local.get $chosenI)))
      (call $w_copy (call $gate_table_day (local.get $table) (local.get $chosenJ)))))

  ;; Estimación histórica desde el primer día del año. La división redondea hacia abajo.
  (func $oldJumpGuess (param $anchor i32) (param $target i32) (result i32)
    (local $first i32) (local $d i32) (local $neg i32) (local $i i32) (local $v i64) (local $r i64)
    (local.set $first (call $w_copy (call $year_open_day (local.get $anchor))))
    (call $w_add_small_signed_inplace (local.get $first) (i32.const 1))
    (local.set $neg (i32.lt_s (call $w_cmp (local.get $target) (local.get $first)) (i32.const 0)))
    (local.set $d (call $w_abs_diff (local.get $target) (local.get $first)))
    (local.set $i (call $w_len (local.get $d)))
    (block $done (loop $divide
      (br_if $done (i32.eqz (local.get $i)))
      (local.set $i (i32.sub (local.get $i) (i32.const 1)))
      (local.set $v (i64.add (i64.shl (local.get $r) (i64.const 30))
                             (i64.extend_i32_u (call $w_limb (local.get $d) (local.get $i)))))
      (call $w_set_limb_internal (local.get $d) (local.get $i)
        (i32.wrap_i64 (i64.div_u (local.get $v) (i64.const 365))))
      (local.set $r (i64.rem_u (local.get $v) (i64.const 365)))
      (br $divide)))
    (call $w_set_sign (local.get $d) (if (result i32) (local.get $neg) (then (i32.const -1)) (else (i32.const 1))))
    (call $w_normalize (local.get $d))
    (if (i32.and (local.get $neg) (i64.ne (local.get $r) (i64.const 0)))
      (then (call $w_add_small_signed_inplace (local.get $d) (i32.const -1))))
    (call $w_add_signed (call $year_number (local.get $anchor)) (local.get $d)))

  ;; PATCH18. Los años no duran siempre 365 días. La estimación es solo
  ;; diagnóstica y sus temporales se liberan antes de caminar año a año.
  (func $ignoreJumpEstimate (param $anchor i32) (param $target i32)
    (local $mark i32)
    (local.set $mark (global.get $W_HEAP))
    (drop (call $oldJumpGuess (local.get $anchor) (local.get $target)))
    (global.set $W_HEAP (local.get $mark)))

  ;; Etapa 55. Solo los cinco valores del año actual sobreviven al paso.
  ;; Cada componente admite cinco miembros de 30 bits, sin compartir punteros.
  ;; Los días de la interfaz i64 más una ventana de 5778 días necesitan como
  ;; máximo 65 bits. El índice de puerta y el año crecen más despacio que el día.
  (func $guardarVecino (param $destino i32) (param $origen i32) (param $marca i32) (result i32)
    (local $k i32) (local $a i32) (local $b i32)
    (if (i32.or (i32.ge_u (local.get $destino) (local.get $marca))
                (i32.lt_u (local.get $origen) (local.get $marca))) (then unreachable))
    (loop $campo
      (local.set $a (i32.load (i32.add (local.get $destino) (local.get $k))))
      (local.set $b (i32.load (i32.add (local.get $origen) (local.get $k))))
      (if (i32.ge_u (local.get $a) (local.get $marca)) (then unreachable))
      (call $w_assign (local.get $a) (local.get $b))
      (if (call $w_cmp (local.get $a) (local.get $b)) (then unreachable))
      (local.set $k (i32.add (local.get $k) (i32.const 4)))
      (br_if $campo (i32.lt_u (local.get $k) (i32.const 20))))
    (call $metrica (i32.const 34088))
    (global.set $W_HEAP (local.get $marca))
    (local.get $destino))
  (func $find_target_year_wide (param $cDay i32) (param $tDay i32) (result i32)
    (local $y i32) (local $fijo i32) (local $marca i32)
    (local.set $fijo (call $year_new
      (call $w_new (i32.const 5)) (call $w_new (i32.const 5)) (call $w_new (i32.const 5))
      (call $w_new (i32.const 5)) (call $w_new (i32.const 5))))
    (local.set $marca (global.get $W_HEAP))
    (local.set $y (call $year5000_wide (local.get $cDay)))
    (local.set $y (call $guardarVecino (local.get $fijo) (local.get $y) (local.get $marca)))
    (call $ignoreJumpEstimate (local.get $y) (local.get $tDay))
    (block $forwardDone (loop $forward
      (br_if $forwardDone (i32.le_s (call $w_cmp (local.get $tDay) (call $year_close_day (local.get $y))) (i32.const 0)))
      (local.set $y (call $next_year_wide (local.get $cDay) (local.get $y)))
      (local.set $y (call $guardarVecino (local.get $fijo) (local.get $y) (local.get $marca)))
      (br $forward)))
    (block $backwardDone (loop $backward
      (br_if $backwardDone (i32.eqz (i32.le_s (call $w_cmp (local.get $tDay) (call $year_open_day (local.get $y))) (i32.const 0))))
      (local.set $y (call $previous_year_wide (local.get $cDay) (local.get $y)))
      (local.set $y (call $guardarVecino (local.get $fijo) (local.get $y) (local.get $marca)))
      (br $backward)))
    (local.get $y))

  (global $s_BASE i64 (i64.const 1073741824))

  (global $s_MASK i64 (i64.const 1073741823))

  (global $s_MAXL i32 (i32.const 1100))

  (global $s_CELL i32 (i32.const 4416))

  (global $s_M i32 (i32.const 65536))

  (global $s_ONE i32 (i32.const 69952))

  (global $s_FIRST i32 (i32.const 74368))

  (global $s_CUR i32 (i32.const 78784))

  (global $s_N i32 (i32.const 83200))

  (global $s_Q i32 (i32.const 87616))

  (global $s_R i32 (i32.const 92032))

  (global $s_LIMIT i32 (i32.const 96448))

  (global $s_SPACE i32 (i32.const 100864))

  (global $s_WIDE i32 (i32.const 105280))

  (global $s_WEIGHT i32 (i32.const 109696))

  (global $s_DIGIT i32 (i32.const 114112))

  (global $s_TERM i32 (i32.const 118528))

  (global $s_TMP0 i32 (i32.const 122944))

  (global $s_TMP1 i32 (i32.const 127360))

  (global $s_TMP2 i32 (i32.const 131776))

  (global $s_TMP3 i32 (i32.const 136192))

  (global $s_SHIFTED i32 (i32.const 140608))

  (global $s_RESULT i32 (i32.const 145024))

  (func $s_len (param $s_p i32) (result i32) (i32.load (local.get $s_p)))

  (func $s_set_len (param $s_p i32) (param $s_n i32) (i32.store (local.get $s_p) (local.get $s_n)))

  (func $s_la (param $s_p i32) (param $s_i i32) (result i32)
    (i32.add (i32.add (local.get $s_p) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4))))

  (func $s_limb (param $s_p i32) (param $s_i i32) (result i32) (i32.load (call $s_la (local.get $s_p) (local.get $s_i))))

  (func $s_set_limb (param $s_p i32) (param $s_i i32) (param $s_v i32)
    (if (i32.ge_u (local.get $s_i) (global.get $s_MAXL)) (then unreachable))
    (i32.store (call $s_la (local.get $s_p) (local.get $s_i)) (local.get $s_v)))

  (func $s_zero (param $s_p i32) (call $s_set_len (local.get $s_p) (i32.const 0)))

  (func $s_normalize (param $s_p i32)
    (local $s_n i32)
    (local.set $s_n (call $s_len (local.get $s_p)))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.eqz (local.get $s_n)))
      (br_if $s_done (i32.ne (call $s_limb (local.get $s_p) (i32.sub (local.get $s_n) (i32.const 1))) (i32.const 0)))
      (local.set $s_n (i32.sub (local.get $s_n) (i32.const 1)))
      (br $s_again)))
    (call $s_set_len (local.get $s_p) (local.get $s_n)))

  (func $s_copy (param $s_dst i32) (param $s_src i32)
    (local $s_i i32) (local $s_n i32)
    (if (i32.eq (local.get $s_dst) (local.get $s_src)) (then (return)))
    (local.set $s_n (call $s_len (local.get $s_src)))
    (call $s_set_len (local.get $s_dst) (local.get $s_n))
    (local.set $s_i (i32.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.ge_u (local.get $s_i) (local.get $s_n)))
      (call $s_set_limb (local.get $s_dst) (local.get $s_i) (call $s_limb (local.get $s_src) (local.get $s_i)))
      (local.set $s_i (i32.add (local.get $s_i) (i32.const 1)))
      (br $s_again))))

  (func $s_from_u64 (param $s_p i32) (param $s_x i64)
    (local $s_n i32)
    (call $s_zero (local.get $s_p))
    (local.set $s_n (i32.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i64.eqz (local.get $s_x)))
      (call $s_set_limb (local.get $s_p) (local.get $s_n) (i32.wrap_i64 (i64.and (local.get $s_x) (global.get $s_MASK))))
      (local.set $s_x (i64.shr_u (local.get $s_x) (i64.const 30)))
      (local.set $s_n (i32.add (local.get $s_n) (i32.const 1)))
      (br $s_again)))
    (call $s_set_len (local.get $s_p) (local.get $s_n)))

  (func $s_init_constants
    ;; M = 2^127-1 = [2^30-1,2^30-1,2^30-1,2^30-1,127] en base 2^30.
    (call $s_set_len (global.get $s_M) (i32.const 5))
    (call $s_set_limb (global.get $s_M) (i32.const 0) (i32.const 1073741823))
    (call $s_set_limb (global.get $s_M) (i32.const 1) (i32.const 1073741823))
    (call $s_set_limb (global.get $s_M) (i32.const 2) (i32.const 1073741823))
    (call $s_set_limb (global.get $s_M) (i32.const 3) (i32.const 1073741823))
    (call $s_set_limb (global.get $s_M) (i32.const 4) (i32.const 127))
    (call $s_from_u64 (global.get $s_ONE) (i64.const 1)))

  (func $s_cmp (param $s_a i32) (param $s_b i32) (result i32)
    (local $s_laa i32) (local $s_lb i32) (local $s_i i32) (local $s_av i32) (local $s_bv i32)
    (local.set $s_laa (call $s_len (local.get $s_a))) (local.set $s_lb (call $s_len (local.get $s_b)))
    (if (i32.lt_u (local.get $s_laa) (local.get $s_lb)) (then (return (i32.const -1))))
    (if (i32.gt_u (local.get $s_laa) (local.get $s_lb)) (then (return (i32.const 1))))
    (local.set $s_i (local.get $s_laa))
    (block $s_eq (loop $s_again
      (br_if $s_eq (i32.eqz (local.get $s_i)))
      (local.set $s_i (i32.sub (local.get $s_i) (i32.const 1)))
      (local.set $s_av (call $s_limb (local.get $s_a) (local.get $s_i)))
      (local.set $s_bv (call $s_limb (local.get $s_b) (local.get $s_i)))
      (if (i32.lt_u (local.get $s_av) (local.get $s_bv)) (then (return (i32.const -1))))
      (if (i32.gt_u (local.get $s_av) (local.get $s_bv)) (then (return (i32.const 1))))
      (br $s_again)))
    (i32.const 0))

  (func $s_add (param $s_dst i32) (param $s_a i32) (param $s_b i32)
    (local $s_na i32) (local $s_nb i32) (local $s_n i32) (local $s_i i32)
    (local $s_carry i64) (local $s_av i64) (local $s_bv i64) (local $s_s i64)
    (if (i32.eq (local.get $s_dst) (local.get $s_a)) (then (call $s_copy (global.get $s_TMP3) (local.get $s_a)) (local.set $s_a (global.get $s_TMP3))))
    (if (i32.eq (local.get $s_dst) (local.get $s_b)) (then (call $s_copy (global.get $s_TMP2) (local.get $s_b)) (local.set $s_b (global.get $s_TMP2))))
    (local.set $s_na (call $s_len (local.get $s_a))) (local.set $s_nb (call $s_len (local.get $s_b)))
    (local.set $s_n (select (local.get $s_na) (local.get $s_nb) (i32.gt_u (local.get $s_na) (local.get $s_nb))))
    (local.set $s_i (i32.const 0)) (local.set $s_carry (i64.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.ge_u (local.get $s_i) (local.get $s_n)))
      (local.set $s_av (if (result i64) (i32.lt_u (local.get $s_i) (local.get $s_na)) (then (i64.extend_i32_u (call $s_limb (local.get $s_a) (local.get $s_i)))) (else (i64.const 0))))
      (local.set $s_bv (if (result i64) (i32.lt_u (local.get $s_i) (local.get $s_nb)) (then (i64.extend_i32_u (call $s_limb (local.get $s_b) (local.get $s_i)))) (else (i64.const 0))))
      (local.set $s_s (i64.add (i64.add (local.get $s_av) (local.get $s_bv)) (local.get $s_carry)))
      (call $s_set_limb (local.get $s_dst) (local.get $s_i) (i32.wrap_i64 (i64.and (local.get $s_s) (global.get $s_MASK))))
      (local.set $s_carry (i64.shr_u (local.get $s_s) (i64.const 30)))
      (local.set $s_i (i32.add (local.get $s_i) (i32.const 1)))
      (br $s_again)))
    (if (i64.ne (local.get $s_carry) (i64.const 0))
      (then (call $s_set_limb (local.get $s_dst) (local.get $s_n) (i32.wrap_i64 (local.get $s_carry))) (local.set $s_n (i32.add (local.get $s_n) (i32.const 1)))))
    (call $s_set_len (local.get $s_dst) (local.get $s_n)))

  (func $s_sub (param $s_dst i32) (param $s_a i32) (param $s_b i32)
    ;; Requiere a>=b.
    (local $s_na i32) (local $s_nb i32) (local $s_i i32) (local $s_borrow i64) (local $s_av i64) (local $s_bv i64) (local $s_v i64)
    (if (i32.lt_s (call $s_cmp (local.get $s_a) (local.get $s_b)) (i32.const 0)) (then unreachable))
    (if (i32.eq (local.get $s_dst) (local.get $s_a)) (then (call $s_copy (global.get $s_TMP3) (local.get $s_a)) (local.set $s_a (global.get $s_TMP3))))
    (if (i32.eq (local.get $s_dst) (local.get $s_b)) (then (call $s_copy (global.get $s_TMP2) (local.get $s_b)) (local.set $s_b (global.get $s_TMP2))))
    (local.set $s_na (call $s_len (local.get $s_a))) (local.set $s_nb (call $s_len (local.get $s_b)))
    (local.set $s_i (i32.const 0)) (local.set $s_borrow (i64.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.ge_u (local.get $s_i) (local.get $s_na)))
      (local.set $s_av (i64.extend_i32_u (call $s_limb (local.get $s_a) (local.get $s_i))))
      (local.set $s_bv (if (result i64) (i32.lt_u (local.get $s_i) (local.get $s_nb)) (then (i64.extend_i32_u (call $s_limb (local.get $s_b) (local.get $s_i)))) (else (i64.const 0))))
      (local.set $s_v (i64.sub (i64.sub (local.get $s_av) (local.get $s_bv)) (local.get $s_borrow)))
      (if (i64.lt_s (local.get $s_v) (i64.const 0))
        (then (local.set $s_v (i64.add (local.get $s_v) (global.get $s_BASE))) (local.set $s_borrow (i64.const 1)))
        (else (local.set $s_borrow (i64.const 0))))
      (call $s_set_limb (local.get $s_dst) (local.get $s_i) (i32.wrap_i64 (local.get $s_v)))
      (local.set $s_i (i32.add (local.get $s_i) (i32.const 1)))
      (br $s_again)))
    (if (i64.ne (local.get $s_borrow) (i64.const 0)) (then unreachable))
    (call $s_set_len (local.get $s_dst) (local.get $s_na)) (call $s_normalize (local.get $s_dst)))

  (func $s_add_small (param $s_dst i32) (param $s_a i32) (param $s_x i32)
    (call $s_from_u64 (global.get $s_TMP0) (i64.extend_i32_u (local.get $s_x)))
    (call $s_add (local.get $s_dst) (local.get $s_a) (global.get $s_TMP0)))

  (func $s_sub_small (param $s_dst i32) (param $s_a i32) (param $s_x i32)
    (call $s_from_u64 (global.get $s_TMP0) (i64.extend_i32_u (local.get $s_x)))
    (call $s_sub (local.get $s_dst) (local.get $s_a) (global.get $s_TMP0)))

  (func $s_mul (param $s_dst i32) (param $s_a i32) (param $s_b i32)
    (local $s_na i32) (local $s_nb i32) (local $s_i i32) (local $s_j i32) (local $s_k i32)
    (local $s_carry i64) (local $s_cur i64) (local $s_prod i64)
    (if (i32.eq (local.get $s_dst) (local.get $s_a)) (then (call $s_copy (global.get $s_TMP3) (local.get $s_a)) (local.set $s_a (global.get $s_TMP3))))
    (if (i32.eq (local.get $s_dst) (local.get $s_b)) (then (call $s_copy (global.get $s_TMP2) (local.get $s_b)) (local.set $s_b (global.get $s_TMP2))))
    (local.set $s_na (call $s_len (local.get $s_a))) (local.set $s_nb (call $s_len (local.get $s_b)))
    (if (i32.gt_u (i32.add (local.get $s_na) (local.get $s_nb)) (global.get $s_MAXL)) (then unreachable))
    (call $s_zero (local.get $s_dst))
    (local.set $s_k (i32.const 0))
    (block $s_zd (loop $s_zl
      (br_if $s_zd (i32.ge_u (local.get $s_k) (i32.add (local.get $s_na) (local.get $s_nb))))
      (call $s_set_limb (local.get $s_dst) (local.get $s_k) (i32.const 0))
      (local.set $s_k (i32.add (local.get $s_k) (i32.const 1))) (br $s_zl)))
    (call $s_set_len (local.get $s_dst) (i32.add (local.get $s_na) (local.get $s_nb)))
    (local.set $s_i (i32.const 0))
    (block $s_donei (loop $s_li
      (br_if $s_donei (i32.ge_u (local.get $s_i) (local.get $s_na)))
      (local.set $s_carry (i64.const 0)) (local.set $s_j (i32.const 0))
      (block $s_donej (loop $s_lj
        (br_if $s_donej (i32.ge_u (local.get $s_j) (local.get $s_nb)))
        (local.set $s_k (i32.add (local.get $s_i) (local.get $s_j)))
        (local.set $s_prod (i64.mul (i64.extend_i32_u (call $s_limb (local.get $s_a) (local.get $s_i))) (i64.extend_i32_u (call $s_limb (local.get $s_b) (local.get $s_j)))))
        (local.set $s_cur (i64.add (i64.add (i64.extend_i32_u (call $s_limb (local.get $s_dst) (local.get $s_k))) (local.get $s_prod)) (local.get $s_carry)))
        (call $s_set_limb (local.get $s_dst) (local.get $s_k) (i32.wrap_i64 (i64.and (local.get $s_cur) (global.get $s_MASK))))
        (local.set $s_carry (i64.shr_u (local.get $s_cur) (i64.const 30)))
        (local.set $s_j (i32.add (local.get $s_j) (i32.const 1))) (br $s_lj)))
      (local.set $s_k (i32.add (local.get $s_i) (local.get $s_nb)))
      (block $s_carrydone
        (loop $s_carryloop
          (br_if $s_carrydone (i64.eqz (local.get $s_carry)))
          (if (i32.ge_u (local.get $s_k) (global.get $s_MAXL)) (then unreachable))
          (local.set $s_cur (i64.add (i64.extend_i32_u (call $s_limb (local.get $s_dst) (local.get $s_k))) (local.get $s_carry)))
          (call $s_set_limb (local.get $s_dst) (local.get $s_k) (i32.wrap_i64 (i64.and (local.get $s_cur) (global.get $s_MASK))))
          (local.set $s_carry (i64.shr_u (local.get $s_cur) (i64.const 30)))
          (local.set $s_k (i32.add (local.get $s_k) (i32.const 1)))
          (br $s_carryloop)))
      (local.set $s_i (i32.add (local.get $s_i) (i32.const 1))) (br $s_li)))
    (call $s_normalize (local.get $s_dst)))

  (func $s_bitlen (param $s_a i32) (result i32)
    (local $s_n i32) (local $s_top i32) (local $s_bits i32)
    (local.set $s_n (call $s_len (local.get $s_a)))
    (if (i32.eqz (local.get $s_n)) (then (return (i32.const 0))))
    (local.set $s_top (call $s_limb (local.get $s_a) (i32.sub (local.get $s_n) (i32.const 1))))
    (local.set $s_bits (i32.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.eqz (local.get $s_top)))
      (local.set $s_top (i32.shr_u (local.get $s_top) (i32.const 1)))
      (local.set $s_bits (i32.add (local.get $s_bits) (i32.const 1))) (br $s_again)))
    (i32.add (i32.mul (i32.sub (local.get $s_n) (i32.const 1)) (i32.const 30)) (local.get $s_bits)))

  (func $s_shift_left_bits (param $s_dst i32) (param $s_a i32) (param $s_bits i32)
    (local $s_word i32) (local $s_rem i32) (local $s_na i32) (local $s_i i32) (local $s_out i32)
    (local $s_v i64) (local $s_carry i64)
    (local.set $s_word (i32.div_u (local.get $s_bits) (i32.const 30)))
    (local.set $s_rem (i32.rem_u (local.get $s_bits) (i32.const 30)))
    (local.set $s_na (call $s_len (local.get $s_a)))
    (if (i32.gt_u (i32.add (i32.add (local.get $s_na) (local.get $s_word)) (i32.const 1)) (global.get $s_MAXL)) (then unreachable))
    (call $s_zero (local.get $s_dst))
    (local.set $s_i (i32.const 0))
    (block $s_zdone (loop $s_zl (br_if $s_zdone (i32.ge_u (local.get $s_i) (i32.add (i32.add (local.get $s_na) (local.get $s_word)) (i32.const 1)))) (call $s_set_limb (local.get $s_dst) (local.get $s_i) (i32.const 0)) (local.set $s_i (i32.add (local.get $s_i) (i32.const 1))) (br $s_zl)))
    (local.set $s_carry (i64.const 0)) (local.set $s_i (i32.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.ge_u (local.get $s_i) (local.get $s_na)))
      (local.set $s_v (i64.or (i64.shl (i64.extend_i32_u (call $s_limb (local.get $s_a) (local.get $s_i))) (i64.extend_i32_u (local.get $s_rem))) (local.get $s_carry)))
      (local.set $s_out (i32.add (local.get $s_i) (local.get $s_word)))
      (call $s_set_limb (local.get $s_dst) (local.get $s_out) (i32.wrap_i64 (i64.and (local.get $s_v) (global.get $s_MASK))))
      (local.set $s_carry (if (result i64) (i32.eqz (local.get $s_rem)) (then (i64.const 0)) (else (i64.shr_u (local.get $s_v) (i64.const 30)))))
      (local.set $s_i (i32.add (local.get $s_i) (i32.const 1))) (br $s_again)))
    (if (i64.ne (local.get $s_carry) (i64.const 0)) (then (call $s_set_limb (local.get $s_dst) (i32.add (local.get $s_na) (local.get $s_word)) (i32.wrap_i64 (local.get $s_carry))) (call $s_set_len (local.get $s_dst) (i32.add (i32.add (local.get $s_na) (local.get $s_word)) (i32.const 1)))) (else (call $s_set_len (local.get $s_dst) (i32.add (local.get $s_na) (local.get $s_word)))))
    (call $s_normalize (local.get $s_dst)))

  (func $s_set_bit (param $s_p i32) (param $s_bit i32)
    (local $s_w i32) (local $s_r i32) (local $s_n i32)
    (local.set $s_w (i32.div_u (local.get $s_bit) (i32.const 30))) (local.set $s_r (i32.rem_u (local.get $s_bit) (i32.const 30)))
    (if (i32.ge_u (local.get $s_w) (global.get $s_MAXL)) (then unreachable))
    (local.set $s_n (call $s_len (local.get $s_p)))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.gt_u (local.get $s_n) (local.get $s_w)))
      (call $s_set_limb (local.get $s_p) (local.get $s_n) (i32.const 0))
      (local.set $s_n (i32.add (local.get $s_n) (i32.const 1))) (br $s_again)))
    (call $s_set_len (local.get $s_p) (local.get $s_n))
    (call $s_set_limb (local.get $s_p) (local.get $s_w) (i32.or (call $s_limb (local.get $s_p) (local.get $s_w)) (i32.shl (i32.const 1) (local.get $s_r)))))

  (func $s_divmod_q_lt_m (param $s_q i32) (param $s_r i32) (param $s_n i32) (param $s_d i32)
    (local $s_shift i32)
    (if (i32.eqz (call $s_len (local.get $s_d))) (then unreachable))
    (call $s_zero (local.get $s_q)) (call $s_copy (local.get $s_r) (local.get $s_n))
    (if (i32.lt_s (call $s_cmp (local.get $s_r) (local.get $s_d)) (i32.const 0)) (then (return)))
    (local.set $s_shift (i32.sub (call $s_bitlen (local.get $s_r)) (call $s_bitlen (local.get $s_d))))
    (if (i32.gt_u (local.get $s_shift) (i32.const 127)) (then unreachable))
    (block $s_done (loop $s_again
      (call $s_shift_left_bits (global.get $s_SHIFTED) (local.get $s_d) (local.get $s_shift))
      (if (i32.ge_s (call $s_cmp (local.get $s_r) (global.get $s_SHIFTED)) (i32.const 0))
        (then (call $s_sub (local.get $s_r) (local.get $s_r) (global.get $s_SHIFTED)) (call $s_set_bit (local.get $s_q) (local.get $s_shift))))
      (br_if $s_done (i32.eqz (local.get $s_shift)))
      (local.set $s_shift (i32.sub (local.get $s_shift) (i32.const 1)))
      (br $s_again))))

  (func $s_ring_step (param $s_x i32) (param $s_step i32)
    (if (i32.eq (local.get $s_step) (i32.const 1))
      (then (if (i32.eqz (call $s_cmp (local.get $s_x) (global.get $s_M))) (then (call $s_copy (local.get $s_x) (global.get $s_ONE))) (else (call $s_add_small (local.get $s_x) (local.get $s_x) (i32.const 1)))))
      (else (if (i32.eqz (call $s_cmp (local.get $s_x) (global.get $s_ONE))) (then (call $s_copy (local.get $s_x) (global.get $s_M))) (else (call $s_sub_small (local.get $s_x) (local.get $s_x) (i32.const 1)))))))

  (func $s_wide_ring_step (param $s_x i32) (param $s_space i32) (param $s_step i32)
    (if (i32.eq (local.get $s_step) (i32.const 1))
      (then (if (i32.eqz (call $s_cmp (local.get $s_x) (local.get $s_space))) (then (call $s_copy (local.get $s_x) (global.get $s_ONE))) (else (call $s_add_small (local.get $s_x) (local.get $s_x) (i32.const 1)))))
      (else (if (i32.eqz (call $s_cmp (local.get $s_x) (global.get $s_ONE))) (then (call $s_copy (local.get $s_x) (local.get $s_space))) (else (call $s_sub_small (local.get $s_x) (local.get $s_x) (i32.const 1)))))))

  ;; PATCH13. El módulo de legado recibe la primera respuesta admitida.
  (func $biasedLegacyPick (param $s_x i32) (param $s_n i32) (param $s_dst i32)
    (call $s_sub_small (global.get $s_TMP0) (local.get $s_x) (i32.const 1))
    (call $s_divmod_q_lt_m (global.get $s_Q) (global.get $s_R) (global.get $s_TMP0) (local.get $s_n))
    (call $s_add_small (local.get $s_dst) (global.get $s_R) (i32.const 1)))

  (func $s_choose_short (param $s_first i32) (param $s_step i32) (param $s_n i32) (param $s_dst i32)
    ;; q=floor(M/N), limit=q*N. Como M < N*M, divmod_q_lt_m es válido.
    (call $s_divmod_q_lt_m (global.get $s_Q) (global.get $s_R) (global.get $s_M) (local.get $s_n))
    (call $s_mul (global.get $s_LIMIT) (global.get $s_Q) (local.get $s_n))
    (call $s_copy (global.get $s_CUR) (local.get $s_first))
    (block $s_accept (loop $s_again
      (br_if $s_accept (i32.le_s (call $s_cmp (global.get $s_CUR) (global.get $s_LIMIT)) (i32.const 0)))
      (call $s_ring_step (global.get $s_CUR) (local.get $s_step))
      (br $s_again)))
    (call $biasedLegacyPick (global.get $s_CUR) (local.get $s_n) (local.get $s_dst)))

  ;; PATCH14. Solo N>M. El rechazo mueve el entero amplio sin leer más respuestas.
  (func $wideDetour (param $s_first i32) (param $s_step i32) (param $s_n i32) (param $s_dst i32)
    (local $s_places i32) (local $s_j i32)
    (call $s_copy (global.get $s_SPACE) (global.get $s_M))
    (local.set $s_places (i32.const 1))
    (block $s_pd (loop $s_pl
      (br_if $s_pd (i32.ge_s (call $s_cmp (global.get $s_SPACE) (local.get $s_n)) (i32.const 0)))
      (call $s_mul (global.get $s_SPACE) (global.get $s_SPACE) (global.get $s_M))
      (local.set $s_places (i32.add (local.get $s_places) (i32.const 1)))
      (br $s_pl)))
    ;; valor amplio = 1 + Σ dígito_j*M^j; los dígitos proceden del mismo anillo de respuestas.
    (call $s_copy (global.get $s_WIDE) (global.get $s_ONE))
    (call $s_copy (global.get $s_WEIGHT) (global.get $s_ONE))
    (call $s_copy (global.get $s_CUR) (local.get $s_first))
    (local.set $s_j (i32.const 0))
    (block $s_wd (loop $s_wl
      (br_if $s_wd (i32.ge_u (local.get $s_j) (local.get $s_places)))
      (call $s_sub_small (global.get $s_DIGIT) (global.get $s_CUR) (i32.const 1))
      (call $s_mul (global.get $s_TERM) (global.get $s_WEIGHT) (global.get $s_DIGIT))
      (call $s_add (global.get $s_WIDE) (global.get $s_WIDE) (global.get $s_TERM))
      (if (i32.lt_u (i32.add (local.get $s_j) (i32.const 1)) (local.get $s_places)) (then (call $s_mul (global.get $s_WEIGHT) (global.get $s_WEIGHT) (global.get $s_M))))
      (call $s_ring_step (global.get $s_CUR) (local.get $s_step))
      (local.set $s_j (i32.add (local.get $s_j) (i32.const 1)))
      (br $s_wl)))
    ;; espacio < N*M por minimalidad, así que q=floor(space/N)<M.
    (call $s_divmod_q_lt_m (global.get $s_Q) (global.get $s_R) (global.get $s_SPACE) (local.get $s_n))
    (call $s_mul (global.get $s_LIMIT) (global.get $s_Q) (local.get $s_n))
    (block $s_acc (loop $s_rej
      (br_if $s_acc (i32.le_s (call $s_cmp (global.get $s_WIDE) (global.get $s_LIMIT)) (i32.const 0)))
      (call $s_wide_ring_step (global.get $s_WIDE) (global.get $s_SPACE) (local.get $s_step))
      (br $s_rej)))
    (call $biasedLegacyPick (global.get $s_WIDE) (local.get $s_n) (local.get $s_dst)))

  (func $s_choose (param $s_first i32) (param $s_step i32) (param $s_n i32) (param $s_dst i32)
    (if (i32.le_s (call $s_cmp (local.get $s_n) (global.get $s_M)) (i32.const 0))
      (then (call $s_choose_short (local.get $s_first) (local.get $s_step) (local.get $s_n) (local.get $s_dst)))
      (else (call $wideDetour (local.get $s_first) (local.get $s_step) (local.get $s_n) (local.get $s_dst)))))

  (global $s_BC_POS i32 (i32.const 149440))

  (global $s_BC_NEG i32 (i32.const 153856))

  (global $s_BC_A i32 (i32.const 158272))

  (global $s_BC_B i32 (i32.const 162688))

  (global $s_BC_TERM i32 (i32.const 167104))

  (global $s_BC_COUNT i32 (i32.const 171520))

  (global $s_BC_RANK i32 (i32.const 175936))

  (global $s_LENGTHS i32 (i32.const 180352))

  (func $s_mul_small (param $s_dst i32) (param $s_a i32) (param $s_x i32)
    (local $s_n i32) (local $s_i i32) (local $s_carry i64) (local $s_v i64)
    (if (i32.eq (local.get $s_dst) (local.get $s_a)) (then (call $s_copy (global.get $s_TMP3) (local.get $s_a)) (local.set $s_a (global.get $s_TMP3))))
    (if (i32.eqz (local.get $s_x)) (then (call $s_zero (local.get $s_dst)) (return)))
    (local.set $s_n (call $s_len (local.get $s_a))) (local.set $s_i (i32.const 0)) (local.set $s_carry (i64.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.ge_u (local.get $s_i) (local.get $s_n)))
      (local.set $s_v (i64.add (i64.mul (i64.extend_i32_u (call $s_limb (local.get $s_a) (local.get $s_i))) (i64.extend_i32_u (local.get $s_x))) (local.get $s_carry)))
      (call $s_set_limb (local.get $s_dst) (local.get $s_i) (i32.wrap_i64 (i64.and (local.get $s_v) (global.get $s_MASK))))
      (local.set $s_carry (i64.shr_u (local.get $s_v) (i64.const 30)))
      (local.set $s_i (i32.add (local.get $s_i) (i32.const 1))) (br $s_again)))
    (if (i64.ne (local.get $s_carry) (i64.const 0))
      (then (call $s_set_limb (local.get $s_dst) (local.get $s_n) (i32.wrap_i64 (local.get $s_carry))) (local.set $s_n (i32.add (local.get $s_n) (i32.const 1)))))
    (call $s_set_len (local.get $s_dst) (local.get $s_n)))

  (func $s_div_small_exact (param $s_dst i32) (param $s_a i32) (param $s_d i32)
    (local $s_i i32) (local $s_r i64) (local $s_cur i64) (local $s_qv i64) (local $s_n i32)
    (if (i32.eqz (local.get $s_d)) (then unreachable))
    (if (i32.eq (local.get $s_dst) (local.get $s_a)) (then (call $s_copy (global.get $s_TMP3) (local.get $s_a)) (local.set $s_a (global.get $s_TMP3))))
    (local.set $s_n (call $s_len (local.get $s_a))) (call $s_set_len (local.get $s_dst) (local.get $s_n))
    (local.set $s_i (local.get $s_n)) (local.set $s_r (i64.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.eqz (local.get $s_i)))
      (local.set $s_i (i32.sub (local.get $s_i) (i32.const 1)))
      (local.set $s_cur (i64.add (i64.shl (local.get $s_r) (i64.const 30)) (i64.extend_i32_u (call $s_limb (local.get $s_a) (local.get $s_i)))))
      (local.set $s_qv (i64.div_u (local.get $s_cur) (i64.extend_i32_u (local.get $s_d))))
      (local.set $s_r (i64.rem_u (local.get $s_cur) (i64.extend_i32_u (local.get $s_d))))
      (call $s_set_limb (local.get $s_dst) (local.get $s_i) (i32.wrap_i64 (local.get $s_qv)))
      (br $s_again)))
    (if (i64.ne (local.get $s_r) (i64.const 0)) (then unreachable))
    (call $s_normalize (local.get $s_dst)))

  (func $s_binomial (param $s_n i32) (param $s_k i32) (param $s_dst i32)
    (local $s_i i32) (local $s_kk i32)
    (if (i32.or (i32.lt_s (local.get $s_k) (i32.const 0)) (i32.gt_s (local.get $s_k) (local.get $s_n))) (then (call $s_zero (local.get $s_dst)) (return)))
    (local.set $s_kk (local.get $s_k))
    (if (i32.gt_u (local.get $s_kk) (i32.sub (local.get $s_n) (local.get $s_kk))) (then (local.set $s_kk (i32.sub (local.get $s_n) (local.get $s_kk)))))
    (call $s_from_u64 (local.get $s_dst) (i64.const 1))
    (local.set $s_i (i32.const 1))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.gt_u (local.get $s_i) (local.get $s_kk)))
      (call $s_mul_small (local.get $s_dst) (local.get $s_dst) (i32.add (i32.sub (local.get $s_n) (local.get $s_kk)) (local.get $s_i)))
      (call $s_div_small_exact (local.get $s_dst) (local.get $s_dst) (local.get $s_i))
      (local.set $s_i (i32.add (local.get $s_i) (i32.const 1))) (br $s_again))))

  ;; La interfaz antigua pide todas las filas. Medir la carga sin reservarlas.
  (func $legacyAllRowsBytes (param $count i32) (param $k i32) (param $bytes i32)
    (call $s_mul_small (local.get $bytes) (local.get $count) (i32.shl (local.get $k) (i32.const 2))))

  ;; PATCH23. Guardar solo recuentos de sufijos. Si el total reducido supera
  ;; la mitad, contar los déficits respecto de 123 sin invertir la enumeración.
  ;; 48 por 2797 celdas de 48 bytes. 120^47 < 2^330, bastan 11 miembros.
  (global $vlBase i32 (i32.const 50100000))
  (global $vlLength (mut i32) (i32.const 0))
  (global $vlMonths (mut i32) (i32.const 0))
  (global $vlWidth (mut i32) (i32.const 0))
  (global $vlReverse (mut i32) (i32.const 0))

  (func $vlCell (param $d i32) (param $s i32) (result i32)
    (i32.add (global.get $vlBase)
      (i32.mul (i32.add (i32.mul (local.get $d) (i32.const 2797)) (local.get $s)) (i32.const 48))))

  (func $vlRelease
    (global.set $vlLength (i32.const 0))
    (global.set $vlMonths (i32.const 0))
    (memory.fill (global.get $vlBase) (i32.const 0) (i32.const 6444288)))

  (func $vlRead (param $d i32) (param $s i32) (param $dst i32)
    (if (i32.or (i32.gt_u (local.get $d) (i32.const 47)) (i32.gt_u (local.get $s) (global.get $vlWidth))) (then unreachable))
    (call $s_copy (local.get $dst) (call $vlCell (local.get $d) (local.get $s)))
    (call $s_normalize (local.get $dst)))

  (func $VirtualLegacyListCount (param $l i32) (param $k i32) (param $dst i32)
    (local $u i32) (local $v i32) (local $d i32) (local $s i32)
    (local $p i32) (local $prev i32) (local $minus i32) (local $j i32) (local $carry i64)
    (if (i32.or (i32.lt_u (local.get $l) (i32.const 252)) (i32.gt_u (local.get $l) (i32.const 5778))) (then unreachable))
    (if (i32.or (i32.lt_u (local.get $k) (i32.const 3)) (i32.gt_u (local.get $k) (i32.const 47))) (then unreachable))
    (local.set $u (i32.sub (local.get $l) (i32.mul (local.get $k) (i32.const 4))))
    (local.set $v (i32.sub (i32.mul (local.get $k) (i32.const 123)) (local.get $l)))
    (if (i32.or (i32.lt_s (local.get $u) (i32.const 0)) (i32.lt_s (local.get $v) (i32.const 0))) (then unreachable))
    (call $vlRelease)
    (global.set $vlReverse (i32.lt_u (local.get $v) (local.get $u)))
    (global.set $vlWidth (select (local.get $v) (local.get $u) (global.get $vlReverse)))
    (if (i32.gt_u (global.get $vlWidth) (i32.const 2796)) (then unreachable))
    (local.set $d (i32.const 0))
    (loop $ones
      (local.set $p (call $vlCell (local.get $d) (i32.const 0)))
      (i32.store (local.get $p) (i32.const 11))
      (i32.store offset=4 (local.get $p) (i32.const 1))
      (local.set $d (i32.add (local.get $d) (i32.const 1)))
      (br_if $ones (i32.le_u (local.get $d) (local.get $k))))
    ;; T[d,s] = T[d,s−1] + T[d−1,s] − T[d−1,s−120].
    (local.set $d (i32.const 1))
    (loop $rows
      (local.set $s (i32.const 1))
      (block $done (loop $columns
        (br_if $done (i32.gt_u (local.get $s) (global.get $vlWidth)))
        (br_if $done (i32.gt_u (local.get $s) (i32.mul (local.get $d) (i32.const 119))))
        (local.set $p (call $vlCell (local.get $d) (local.get $s)))
        (local.set $prev (i32.sub (local.get $p) (i32.const 134256)))
        ;; La celda [0,1] vale cero y sirve para columnas negativas.
        (local.set $minus (select (i32.sub (local.get $prev) (i32.const 5760))
          (i32.add (global.get $vlBase) (i32.const 48)) (i32.ge_u (local.get $s) (i32.const 120))))
        (i32.store (local.get $p) (i32.const 11))
        (local.set $carry (i64.const 0))
        (local.set $j (i32.const 4))
        (loop $limbs
          (local.set $carry (i64.add (local.get $carry)
            (i64.add (i64.load32_u (i32.sub (i32.add (local.get $p) (local.get $j)) (i32.const 48)))
              (i64.sub (i64.load32_u (i32.add (local.get $prev) (local.get $j)))
                       (i64.load32_u (i32.add (local.get $minus) (local.get $j)))))))
          (i64.store32 (i32.add (local.get $p) (local.get $j)) (i64.and (local.get $carry) (i64.const 1073741823)))
          (local.set $carry (i64.shr_s (local.get $carry) (i64.const 30)))
          (local.set $j (i32.add (local.get $j) (i32.const 4)))
          (br_if $limbs (i32.lt_u (local.get $j) (i32.const 48))))
        (if (i64.ne (local.get $carry) (i64.const 0)) (then unreachable))
        (local.set $s (i32.add (local.get $s) (i32.const 1))) (br $columns)))
      (local.set $d (i32.add (local.get $d) (i32.const 1)))
      (br_if $rows (i32.le_u (local.get $d) (local.get $k))))
    (call $vlRead (local.get $k) (global.get $vlWidth) (local.get $dst))
    (global.set $vlMonths (local.get $k))
    (global.set $vlLength (local.get $l)))

  (func $VirtualLegacyListItemAt1 (param $l i32) (param $k i32) (param $rank i32)
    (local $s i32) (local $left i32) (local $x i32) (local $cost i32) (local $rest i32)
    (if (i32.or (i32.eqz (global.get $vlLength)) (i32.ne (local.get $l) (global.get $vlLength))) (then unreachable))
    (if (i32.ne (local.get $k) (global.get $vlMonths)) (then unreachable))
    (local.set $s (global.get $vlWidth))
    (call $vlRead (local.get $k) (local.get $s) (global.get $s_BC_COUNT))
    (if (i32.or (i32.eqz (call $s_len (local.get $rank)))
      (i32.gt_s (call $s_cmp (local.get $rank) (global.get $s_BC_COUNT)) (i32.const 0))) (then unreachable))
    (local.set $left (local.get $k))
    (loop $position
      (local.set $left (i32.sub (local.get $left) (i32.const 1)))
      (local.set $x (i32.const 4))
      (block $chosen (loop $search
        (if (i32.gt_u (local.get $x) (i32.const 123)) (then unreachable))
        (local.set $cost (select (i32.sub (i32.const 123) (local.get $x))
          (i32.sub (local.get $x) (i32.const 4)) (global.get $vlReverse)))
        (local.set $rest (i32.sub (local.get $s) (local.get $cost)))
        (if (i32.le_u (local.get $rest) (i32.mul (local.get $left) (i32.const 119)))
          (then
            (call $vlRead (local.get $left) (local.get $rest) (global.get $s_BC_COUNT))
            (br_if $chosen (i32.le_s (call $s_cmp (local.get $rank) (global.get $s_BC_COUNT)) (i32.const 0)))
            (call $s_sub (local.get $rank) (local.get $rank) (global.get $s_BC_COUNT))))
        (local.set $x (i32.add (local.get $x) (i32.const 1))) (br $search)))
      (i32.store (i32.add (global.get $s_LENGTHS) (i32.shl
        (i32.sub (i32.sub (local.get $k) (local.get $left)) (i32.const 1)) (i32.const 2))) (local.get $x))
      (local.set $s (local.get $rest))
      (br_if $position (local.get $left)))
    (if (i32.or (local.get $s) (i32.ne (call $s_rank_small (local.get $rank)) (i32.const 1))) (then unreachable)))

  (func $s_count_bounded (param $s_total i32) (param $s_slots i32) (param $s_lo i32) (param $s_hi i32) (param $s_dst i32)
    (local $s_s i32) (local $s_w i32) (local $s_j i32) (local $s_maxj i32) (local $s_n2 i32)
    (if (i32.eqz (local.get $s_slots))
      (then (if (i32.eqz (local.get $s_total)) (then (call $s_from_u64 (local.get $s_dst) (i64.const 1))) (else (call $s_zero (local.get $s_dst)))) (return)))
    (if (i32.or (i32.lt_s (local.get $s_total) (i32.mul (local.get $s_slots) (local.get $s_lo))) (i32.gt_s (local.get $s_total) (i32.mul (local.get $s_slots) (local.get $s_hi))))
      (then (call $s_zero (local.get $s_dst)) (return)))
    (local.set $s_s (i32.sub (local.get $s_total) (i32.mul (local.get $s_slots) (local.get $s_lo))))
    (local.set $s_w (i32.add (i32.sub (local.get $s_hi) (local.get $s_lo)) (i32.const 1)))
    (local.set $s_maxj (i32.div_u (local.get $s_s) (local.get $s_w)))
    (if (i32.gt_u (local.get $s_maxj) (local.get $s_slots)) (then (local.set $s_maxj (local.get $s_slots))))
    (call $s_zero (global.get $s_BC_POS)) (call $s_zero (global.get $s_BC_NEG))
    (local.set $s_j (i32.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.gt_u (local.get $s_j) (local.get $s_maxj)))
      (call $s_binomial (local.get $s_slots) (local.get $s_j) (global.get $s_BC_A))
      (local.set $s_n2 (i32.add (i32.sub (local.get $s_s) (i32.mul (local.get $s_j) (local.get $s_w))) (i32.sub (local.get $s_slots) (i32.const 1))))
      (call $s_binomial (local.get $s_n2) (i32.sub (local.get $s_slots) (i32.const 1)) (global.get $s_BC_B))
      (call $s_mul (global.get $s_BC_TERM) (global.get $s_BC_A) (global.get $s_BC_B))
      (if (i32.eqz (i32.and (local.get $s_j) (i32.const 1)))
        (then (call $s_add (global.get $s_BC_POS) (global.get $s_BC_POS) (global.get $s_BC_TERM)))
        (else (call $s_add (global.get $s_BC_NEG) (global.get $s_BC_NEG) (global.get $s_BC_TERM))))
      (local.set $s_j (i32.add (local.get $s_j) (i32.const 1))) (br $s_again)))
    (if (i32.lt_s (call $s_cmp (global.get $s_BC_POS) (global.get $s_BC_NEG)) (i32.const 0)) (then unreachable))
    (call $s_sub (local.get $s_dst) (global.get $s_BC_POS) (global.get $s_BC_NEG)))

  (func $s_unrank_bounded (param $s_total i32) (param $s_slots0 i32) (param $s_lo i32) (param $s_hi i32) (param $s_rank i32)
    (local $s_rem i32) (local $s_slots i32) (local $s_pos i32) (local $s_x i32)
    (local.set $s_rem (local.get $s_total)) (local.set $s_slots (local.get $s_slots0)) (local.set $s_pos (i32.const 0))
    (block $s_allDone (loop $s_positionLoop
      (br_if $s_allDone (i32.eqz (local.get $s_slots)))
      (local.set $s_x (local.get $s_lo))
      (block $s_chosen (loop $s_candidateLoop
        (br_if $s_chosen (i32.gt_u (local.get $s_x) (local.get $s_hi)))
        (call $s_count_bounded (i32.sub (local.get $s_rem) (local.get $s_x)) (i32.sub (local.get $s_slots) (i32.const 1)) (local.get $s_lo) (local.get $s_hi) (global.get $s_BC_COUNT))
        (if (i32.gt_s (call $s_cmp (local.get $s_rank) (global.get $s_BC_COUNT)) (i32.const 0))
          (then (call $s_sub (local.get $s_rank) (local.get $s_rank) (global.get $s_BC_COUNT)))
          (else
            (i32.store (i32.add (global.get $s_LENGTHS) (i32.mul (local.get $s_pos) (i32.const 4))) (local.get $s_x))
            (local.set $s_rem (i32.sub (local.get $s_rem) (local.get $s_x)))
            (local.set $s_slots (i32.sub (local.get $s_slots) (i32.const 1)))
            (local.set $s_pos (i32.add (local.get $s_pos) (i32.const 1)))
            (br $s_chosen)))
        (local.set $s_x (i32.add (local.get $s_x) (i32.const 1)))
        (br $s_candidateLoop)))
      (if (i32.gt_u (local.get $s_x) (local.get $s_hi)) (then unreachable))
      (br $s_positionLoop)))
    (if (i32.ne (local.get $s_rem) (i32.const 0)) (then unreachable)))

  (global $s_MONTH_COUNT (mut i32) (i32.const 0))

  (global $s_YEAR_LENGTH (mut i32) (i32.const 0))

  (global $s_WS_LENGTHS i32 (i32.const 190000))

  (global $s_WS_RMAX i32 (i32.const 190256))

  (global $s_WS_ROW_A i32 (i32.const 1400000))

  (global $s_WS_ROW_B i32 (i32.const 57000000))

  (global $s_WS_COEFF i32 (i32.const 190512))

  (global $s_WS_ACC i32 (i32.const 194928))

  (global $s_WS_TERM i32 (i32.const 199344))

  (func $s_ws_len (param $s_j i32) (result i32) (i32.load (i32.add (global.get $s_WS_LENGTHS) (i32.mul (local.get $s_j) (i32.const 4)))))

  (func $s_ws_rmax (param $s_a i32) (result i32) (i32.load (i32.add (global.get $s_WS_RMAX) (i32.mul (local.get $s_a) (i32.const 4)))))

  (func $s_ws_at (param $s_base i32) (param $s_r i32) (result i32) (i32.add (local.get $s_base) (i32.mul (local.get $s_r) (global.get $s_CELL))))

  (func $s_ws_prepare
    (local $s_a i32) (local $s_rm i32) (local $s_need i32) (local $s_cur i32)
    (local.set $s_a (i32.const 0)) (local.set $s_rm (i32.const 0))
    (block $s_done (loop $s_again
      (i32.store (i32.add (global.get $s_WS_RMAX) (i32.mul (local.get $s_a) (i32.const 4))) (local.get $s_rm))
      (br_if $s_done (i32.eq (local.get $s_a) (global.get $s_MONTH_COUNT)))
      (local.set $s_rm (i32.add (local.get $s_rm) (i32.sub (call $s_ws_len (local.get $s_a)) (i32.const 1))))
      (local.set $s_a (i32.add (local.get $s_a) (i32.const 1)))
      (br $s_again)))
    (local.set $s_need (i32.div_u (i32.add (i32.add (global.get $s_WS_ROW_B) (i32.mul (i32.add (local.get $s_rm) (i32.const 1)) (global.get $s_CELL))) (i32.const 65535)) (i32.const 65536)))
    (local.set $s_cur (memory.size))
    (if (i32.gt_u (local.get $s_need) (local.get $s_cur)) (then (if (i32.eq (memory.grow (i32.sub (local.get $s_need) (local.get $s_cur))) (i32.const -1)) (then unreachable)))))

  (func $s_ws_copy_fast (param $s_dst i32) (param $s_src i32)
    (local $s_n i32) (local $s_i i32)
    (local.set $s_n (i32.load (local.get $s_src))) (i32.store (local.get $s_dst) (local.get $s_n))
    (local.set $s_i (i32.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.ge_u (local.get $s_i) (local.get $s_n)))
      (i32.store (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4)))
        (i32.load (i32.add (i32.add (local.get $s_src) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4)))))
      (local.set $s_i (i32.add (local.get $s_i) (i32.const 1))) (br $s_again))))

  (func $s_ws_add_inplace_fast (param $s_acc i32) (param $s_x i32)
    (local $s_na i32) (local $s_nx i32) (local $s_n i32) (local $s_i i32)
    (local $s_carry i64) (local $s_av i64) (local $s_xv i64) (local $s_s i64)
    (local.set $s_na (i32.load (local.get $s_acc))) (local.set $s_nx (i32.load (local.get $s_x)))
    (local.set $s_n (select (local.get $s_na) (local.get $s_nx) (i32.gt_u (local.get $s_na) (local.get $s_nx))))
    (local.set $s_i (i32.const 0)) (local.set $s_carry (i64.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.ge_u (local.get $s_i) (local.get $s_n)))
      (local.set $s_av (if (result i64) (i32.lt_u (local.get $s_i) (local.get $s_na))
        (then (i64.extend_i32_u (i32.load (i32.add (i32.add (local.get $s_acc) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4)))))) (else (i64.const 0))))
      (local.set $s_xv (if (result i64) (i32.lt_u (local.get $s_i) (local.get $s_nx))
        (then (i64.extend_i32_u (i32.load (i32.add (i32.add (local.get $s_x) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4)))))) (else (i64.const 0))))
      (local.set $s_s (i64.add (i64.add (local.get $s_av) (local.get $s_xv)) (local.get $s_carry)))
      (i32.store (i32.add (i32.add (local.get $s_acc) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4))) (i32.wrap_i64 (i64.and (local.get $s_s) (global.get $s_MASK))))
      (local.set $s_carry (i64.shr_u (local.get $s_s) (i64.const 30)))
      (local.set $s_i (i32.add (local.get $s_i) (i32.const 1))) (br $s_again)))
    (if (i64.ne (local.get $s_carry) (i64.const 0))
      (then
        (i32.store (i32.add (i32.add (local.get $s_acc) (i32.const 4)) (i32.mul (local.get $s_n) (i32.const 4))) (i32.wrap_i64 (local.get $s_carry)))
        (local.set $s_n (i32.add (local.get $s_n) (i32.const 1)))))
    (i32.store (local.get $s_acc) (local.get $s_n)))

  (func $s_ws_mul_fast (param $s_dst i32) (param $s_big i32) (param $s_smallish i32)
    (local $s_na i32) (local $s_nb i32) (local $s_i i32) (local $s_j i32) (local $s_k i32) (local $s_n i32)
    (local $s_carry i64) (local $s_cur i64) (local $s_prod i64) (local $s_av i64) (local $s_bv i64)
    (local.set $s_na (i32.load (local.get $s_big))) (local.set $s_nb (i32.load (local.get $s_smallish)))
    (if (i32.or (i32.eqz (local.get $s_na)) (i32.eqz (local.get $s_nb))) (then (i32.store (local.get $s_dst) (i32.const 0)) (return)))
    (local.set $s_n (i32.add (local.get $s_na) (local.get $s_nb)))
    (if (i32.gt_u (local.get $s_n) (global.get $s_MAXL)) (then unreachable))
    (i32.store (local.get $s_dst) (local.get $s_n))
    (local.set $s_k (i32.const 0))
    (block $s_zd (loop $s_zl
      (br_if $s_zd (i32.ge_u (local.get $s_k) (local.get $s_n)))
      (i32.store (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (local.get $s_k) (i32.const 4))) (i32.const 0))
      (local.set $s_k (i32.add (local.get $s_k) (i32.const 1))) (br $s_zl)))
    ;; Se itera por el operando pequeño para reducir sobrecarga del bucle externo.
    (local.set $s_j (i32.const 0))
    (block $s_od (loop $s_outer
      (br_if $s_od (i32.ge_u (local.get $s_j) (local.get $s_nb)))
      (local.set $s_bv (i64.extend_i32_u (i32.load (i32.add (i32.add (local.get $s_smallish) (i32.const 4)) (i32.mul (local.get $s_j) (i32.const 4))))))
      (local.set $s_carry (i64.const 0)) (local.set $s_i (i32.const 0))
      (block $s_id (loop $s_inner
        (br_if $s_id (i32.ge_u (local.get $s_i) (local.get $s_na)))
        (local.set $s_k (i32.add (local.get $s_i) (local.get $s_j)))
        (local.set $s_av (i64.extend_i32_u (i32.load (i32.add (i32.add (local.get $s_big) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4))))))
        (local.set $s_prod (i64.mul (local.get $s_av) (local.get $s_bv)))
        (local.set $s_cur (i64.add (i64.add (i64.extend_i32_u (i32.load (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (local.get $s_k) (i32.const 4))))) (local.get $s_prod)) (local.get $s_carry)))
        (i32.store (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (local.get $s_k) (i32.const 4))) (i32.wrap_i64 (i64.and (local.get $s_cur) (global.get $s_MASK))))
        (local.set $s_carry (i64.shr_u (local.get $s_cur) (i64.const 30)))
        (local.set $s_i (i32.add (local.get $s_i) (i32.const 1))) (br $s_inner)))
      (local.set $s_k (i32.add (local.get $s_na) (local.get $s_j)))
      (block $s_cd (loop $s_cl
        (br_if $s_cd (i64.eqz (local.get $s_carry)))
        (local.set $s_cur (i64.add (i64.extend_i32_u (i32.load (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (local.get $s_k) (i32.const 4))))) (local.get $s_carry)))
        (i32.store (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (local.get $s_k) (i32.const 4))) (i32.wrap_i64 (i64.and (local.get $s_cur) (global.get $s_MASK))))
        (local.set $s_carry (i64.shr_u (local.get $s_cur) (i64.const 30)))
        (local.set $s_k (i32.add (local.get $s_k) (i32.const 1))) (br $s_cl)))
      (local.set $s_j (i32.add (local.get $s_j) (i32.const 1))) (br $s_outer)))
    ;; Normalización en línea.
    (block $s_nd (loop $s_nl
      (br_if $s_nd (i32.eqz (local.get $s_n)))
      (br_if $s_nd (i32.ne (i32.load (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (i32.sub (local.get $s_n) (i32.const 1)) (i32.const 4)))) (i32.const 0)))
      (local.set $s_n (i32.sub (local.get $s_n) (i32.const 1))) (br $s_nl)))
    (i32.store (local.get $s_dst) (local.get $s_n)))

  (global $s_WF_OFFSETS i32 (i32.const 210000))

  (global $s_WF_REM i32 (i32.const 211000))

  (global $s_WF_PREFIX i32 (i32.const 212000))

  (global $s_WF_OUT i32 (i32.const 49000000))

  (global $s_WF_COUNTS i32 (i32.const 233000))

  (global $s_WF_FIRSTPOS i32 (i32.const 234000))

  (global $s_WF_LASTPOS i32 (i32.const 235000))

  (global $s_WF_A i32 (i32.const 240000))

  (global $s_WF_BASE_A i32 (i32.const 244416))

  (global $s_WF_ACTIVE_TOTAL i32 (i32.const 248832))

  (global $s_WF_BASE_BLOCK i32 (i32.const 253248))

  (global $s_WF_CAND_BLOCK i32 (i32.const 257664))

  (global $s_WF_CAND_A i32 (i32.const 262080))

  (global $s_WF_FULL_BASE i32 (i32.const 50000000))

  (func $s_wf_is_one (param $s_p i32) (result i32)
    (i32.and
      (i32.eq (call $s_len (local.get $s_p)) (i32.const 1))
      (i32.eq (call $s_limb (local.get $s_p) (i32.const 0)) (i32.const 1))))

  (func $s_wf_mul_binom_inplace (param $s_p i32) (param $s_n i32) (param $s_k0 i32)
    (local $s_k i32) (local $s_i i32)
    (local.set $s_k (local.get $s_k0))
    (if (i32.gt_u (local.get $s_k) (i32.sub (local.get $s_n) (local.get $s_k)))
      (then (local.set $s_k (i32.sub (local.get $s_n) (local.get $s_k)))))
    (local.set $s_i (i32.const 1))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.gt_u (local.get $s_i) (local.get $s_k)))
      (call $s_wf_mul_small_alias
        (local.get $s_p) (local.get $s_p)
        (i32.add (i32.sub (local.get $s_n) (local.get $s_k)) (local.get $s_i)))
      (call $s_wf_div_small_alias (local.get $s_p) (local.get $s_p) (local.get $s_i))
      (local.set $s_i (i32.add (local.get $s_i) (i32.const 1)))
      (br $s_again)))
  )

  (func $s_wf_build_prefix (param $s_b i32) (param $s_a i32) (result i32)
    (local $s_j i32) (local $s_s i32)
    (local.set $s_j (local.get $s_b))
    (local.set $s_s (i32.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.ge_u (local.get $s_j) (local.get $s_a)))
      (local.set $s_s
        (i32.add (local.get $s_s)
          (i32.load (i32.add (global.get $s_WF_REM) (i32.mul (local.get $s_j) (i32.const 4))))))
      (i32.store (i32.add (global.get $s_WF_PREFIX) (i32.mul (local.get $s_j) (i32.const 4))) (local.get $s_s))
      (local.set $s_j (i32.add (local.get $s_j) (i32.const 1)))
      (br $s_again)))
    (local.get $s_s))

  (global $s_WP_ROWOFF i32 (i32.const 270000))

  (global $s_WP_PTR_BASE i32 (i32.const 280000))

  (global $s_WP_ARENA_START i32 (i32.const 83000000))

  (global $s_WP_ARENA (mut i32) (i32.const 83000000))

  (func $s_wp_prepare_offsets
    (local $s_a i32) (local $s_cells i32)
    (call $s_ws_prepare)
    (local.set $s_a (i32.const 0))
    (local.set $s_cells (i32.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.gt_u (local.get $s_a) (global.get $s_MONTH_COUNT)))
      (i32.store (i32.add (global.get $s_WP_ROWOFF) (i32.mul (local.get $s_a) (i32.const 4))) (local.get $s_cells))
      (local.set $s_cells (i32.add (local.get $s_cells) (i32.add (call $s_ws_rmax (local.get $s_a)) (i32.const 1))))
      (local.set $s_a (i32.add (local.get $s_a) (i32.const 1)))
      (br $s_again)))
    ;; La tabla de punteros cabe por debajo de un megabyte para 45 meses y 4922 días.
    (if (i32.ge_u
          (i32.add (global.get $s_WP_PTR_BASE) (i32.mul (local.get $s_cells) (i32.const 4)))
          (global.get $s_WS_ROW_A))
      (then unreachable)))

  (func $s_wp_slot (param $s_a i32) (param $s_r i32) (result i32)
    (i32.add
      (global.get $s_WP_PTR_BASE)
      (i32.mul
        (i32.add
          (i32.load (i32.add (global.get $s_WP_ROWOFF) (i32.mul (local.get $s_a) (i32.const 4))))
          (local.get $s_r))
        (i32.const 4))))

  (func $s_wp_at (param $s_a i32) (param $s_r i32) (result i32)
    (i32.load (call $s_wp_slot (local.get $s_a) (local.get $s_r))))

  (func $s_wp_ensure (param $s_end i32)
    (local $s_curPages i32) (local $s_wantPages i32) (local $s_grow i32)
    (local.set $s_curPages (memory.size))
    (local.set $s_wantPages (i32.div_u (i32.add (local.get $s_end) (i32.const 65535)) (i32.const 65536)))
    (if (i32.gt_u (local.get $s_wantPages) (local.get $s_curPages))
      (then
        ;; Se crece con 256 páginas de holgura para no pedir memory.grow por cada pocos valores.
        (local.set $s_grow (i32.add (i32.sub (local.get $s_wantPages) (local.get $s_curPages)) (i32.const 256)))
        (if (i32.eq (memory.grow (local.get $s_grow)) (i32.const -1)) (then unreachable)))))

  (func $s_wp_pack (param $s_src i32) (result i32)
    (local $s_ptr i32) (local $s_end i32) (local $s_n i32) (local $s_i i32)
    (local.set $s_n (i32.load (local.get $s_src)))
    (local.set $s_ptr (global.get $s_WP_ARENA))
    (local.set $s_end (i32.add (local.get $s_ptr) (i32.add (i32.const 4) (i32.mul (local.get $s_n) (i32.const 4)))))
    (call $s_wp_ensure (local.get $s_end))
    (i32.store (local.get $s_ptr) (local.get $s_n))
    (local.set $s_i (i32.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.ge_u (local.get $s_i) (local.get $s_n)))
      (i32.store
        (i32.add (i32.add (local.get $s_ptr) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4)))
        (i32.load (i32.add (i32.add (local.get $s_src) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4)))))
      (local.set $s_i (i32.add (local.get $s_i) (i32.const 1)))
      (br $s_again)))
    (global.set $s_WP_ARENA (local.get $s_end))
    (local.get $s_ptr))

  (func $s_wp_build (param $s_dst i32)
    (local $s_a i32) (local $s_r i32) (local $s_rm i32) (local $s_qv i32)
    (local $s_childBase i32) (local $s_parentBase i32) (local $s_tmpBase i32) (local $s_packed i32)
    (global.set $s_WP_ARENA (global.get $s_WP_ARENA_START))
    (call $s_wp_prepare_offsets)
    (local.set $s_childBase (global.get $s_WS_ROW_A))
    (local.set $s_parentBase (global.get $s_WS_ROW_B))
    ;; H_45(R)=1; todas esas entradas pueden compartir el mismo ONE inmutable.
    (local.set $s_rm (call $s_ws_rmax (global.get $s_MONTH_COUNT)))
    (local.set $s_r (i32.const 0))
    (block $s_bd (loop $s_bl
      (br_if $s_bd (i32.gt_u (local.get $s_r) (local.get $s_rm)))
      (i32.store (call $s_ws_at (local.get $s_childBase) (local.get $s_r)) (i32.const 1))
      (i32.store offset=4 (call $s_ws_at (local.get $s_childBase) (local.get $s_r)) (i32.const 1))
      (i32.store (call $s_wp_slot (global.get $s_MONTH_COUNT) (local.get $s_r)) (global.get $s_ONE))
      (local.set $s_r (i32.add (local.get $s_r) (i32.const 1)))
      (br $s_bl)))
    (local.set $s_a (i32.sub (global.get $s_MONTH_COUNT) (i32.const 1)))
    (block $s_allDone (loop $s_rows
      (br_if $s_allDone (i32.lt_s (local.get $s_a) (i32.const 0)))
      (local.set $s_qv (call $s_ws_len (local.get $s_a)))
      (local.set $s_rm (call $s_ws_rmax (local.get $s_a)))
      (call $s_from_u64 (global.get $s_WS_COEFF) (i64.const 1))
      (call $s_zero (global.get $s_WS_ACC))
      (local.set $s_r (i32.const 0))
      (block $s_rd (loop $s_cells
        (br_if $s_rd (i32.gt_u (local.get $s_r) (local.get $s_rm)))
        (call $s_ws_mul_fast
          (global.get $s_WS_TERM)
          (call $s_ws_at (local.get $s_childBase) (i32.add (i32.sub (local.get $s_qv) (i32.const 1)) (local.get $s_r)))
          (global.get $s_WS_COEFF))
        (call $s_ws_add_inplace_fast (global.get $s_WS_ACC) (global.get $s_WS_TERM))
        (call $s_ws_copy_fast (call $s_ws_at (local.get $s_parentBase) (local.get $s_r)) (global.get $s_WS_ACC))
        (local.set $s_packed (call $s_wp_pack (call $s_ws_at (local.get $s_parentBase) (local.get $s_r))))
        (i32.store (call $s_wp_slot (local.get $s_a) (local.get $s_r)) (local.get $s_packed))
        (if (i32.lt_u (local.get $s_r) (local.get $s_rm))
          (then
            (call $s_mul_small
              (global.get $s_WS_COEFF) (global.get $s_WS_COEFF)
              (i32.add (i32.sub (local.get $s_qv) (i32.const 1)) (local.get $s_r)))
            (call $s_div_small_exact
              (global.get $s_WS_COEFF) (global.get $s_WS_COEFF)
              (i32.add (local.get $s_r) (i32.const 1)))))
        (local.set $s_r (i32.add (local.get $s_r) (i32.const 1)))
        (br $s_cells)))
      (local.set $s_tmpBase (local.get $s_childBase))
      (local.set $s_childBase (local.get $s_parentBase))
      (local.set $s_parentBase (local.get $s_tmpBase))
      (local.set $s_a (i32.sub (local.get $s_a) (i32.const 1)))
      (br $s_rows)))
    (call $s_ws_copy_fast (local.get $s_dst) (call $s_wp_at (i32.const 0) (i32.const 0))))

  (func $s_wf_mul_small_alias (param $s_dst i32) (param $s_a i32) (param $s_x i32)
    (local $s_n i32) (local $s_i i32) (local $s_carry i64) (local $s_v i64)
    (if (i32.ne (local.get $s_dst) (local.get $s_a)) (then unreachable))
    (if (i32.eqz (local.get $s_x)) (then (i32.store (local.get $s_dst) (i32.const 0)) (return)))
    (local.set $s_n (i32.load (local.get $s_dst)))
    (local.set $s_i (i32.const 0))
    (local.set $s_carry (i64.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.ge_u (local.get $s_i) (local.get $s_n)))
      (local.set $s_v
        (i64.add
          (i64.mul
            (i64.extend_i32_u (i32.load (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4)))))
            (i64.extend_i32_u (local.get $s_x)))
          (local.get $s_carry)))
      (i32.store
        (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4)))
        (i32.wrap_i64 (i64.and (local.get $s_v) (global.get $s_MASK))))
      (local.set $s_carry (i64.shr_u (local.get $s_v) (i64.const 30)))
      (local.set $s_i (i32.add (local.get $s_i) (i32.const 1)))
      (br $s_again)))
    (if (i64.ne (local.get $s_carry) (i64.const 0))
      (then
        (if (i32.ge_u (local.get $s_n) (global.get $s_MAXL)) (then unreachable))
        (i32.store
          (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (local.get $s_n) (i32.const 4)))
          (i32.wrap_i64 (local.get $s_carry)))
        (local.set $s_n (i32.add (local.get $s_n) (i32.const 1)))))
    (i32.store (local.get $s_dst) (local.get $s_n)))

  (func $s_wf_div_small_alias (param $s_dst i32) (param $s_a i32) (param $s_d i32)
    (local $s_n i32) (local $s_i i32) (local $s_r i64) (local $s_cur i64) (local $s_qv i64)
    (if (i32.or (i32.ne (local.get $s_dst) (local.get $s_a)) (i32.eqz (local.get $s_d))) (then unreachable))
    (local.set $s_n (i32.load (local.get $s_dst)))
    (local.set $s_i (local.get $s_n))
    (local.set $s_r (i64.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.eqz (local.get $s_i)))
      (local.set $s_i (i32.sub (local.get $s_i) (i32.const 1)))
      (local.set $s_cur
        (i64.add
          (i64.shl (local.get $s_r) (i64.const 30))
          (i64.extend_i32_u (i32.load (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4))))))
      )
      (local.set $s_qv (i64.div_u (local.get $s_cur) (i64.extend_i32_u (local.get $s_d))))
      (local.set $s_r (i64.rem_u (local.get $s_cur) (i64.extend_i32_u (local.get $s_d))))
      (i32.store
        (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4)))
        (i32.wrap_i64 (local.get $s_qv)))
      (br $s_again)))
    (if (i64.ne (local.get $s_r) (i64.const 0)) (then unreachable))
    (block $s_norm (loop $s_nl
      (br_if $s_norm (i32.eqz (local.get $s_n)))
      (br_if $s_norm
        (i32.ne
          (i32.load (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (i32.sub (local.get $s_n) (i32.const 1)) (i32.const 4))))
          (i32.const 0)))
      (local.set $s_n (i32.sub (local.get $s_n) (i32.const 1)))
      (br $s_nl)))
    (i32.store (local.get $s_dst) (local.get $s_n)))

  (func $s_wf_sub_alias (param $s_dst i32) (param $s_a i32) (param $s_b i32)
    (local $s_na i32) (local $s_nb i32) (local $s_i i32)
    (local $s_borrow i64) (local $s_av i64) (local $s_bv i64) (local $s_v i64)
    (if (i32.ne (local.get $s_dst) (local.get $s_a)) (then unreachable))
    (if (i32.lt_s (call $s_cmp (local.get $s_a) (local.get $s_b)) (i32.const 0)) (then unreachable))
    (local.set $s_na (i32.load (local.get $s_dst)))
    (local.set $s_nb (i32.load (local.get $s_b)))
    (local.set $s_i (i32.const 0))
    (local.set $s_borrow (i64.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.ge_u (local.get $s_i) (local.get $s_na)))
      (local.set $s_av (i64.extend_i32_u (i32.load (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4))))))
      (local.set $s_bv
        (if (result i64) (i32.lt_u (local.get $s_i) (local.get $s_nb))
          (then (i64.extend_i32_u (i32.load (i32.add (i32.add (local.get $s_b) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4))))))
          (else (i64.const 0))))
      (local.set $s_v (i64.sub (i64.sub (local.get $s_av) (local.get $s_bv)) (local.get $s_borrow)))
      (if (i64.lt_s (local.get $s_v) (i64.const 0))
        (then (local.set $s_v (i64.add (local.get $s_v) (global.get $s_BASE))) (local.set $s_borrow (i64.const 1)))
        (else (local.set $s_borrow (i64.const 0))))
      (i32.store
        (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (local.get $s_i) (i32.const 4)))
        (i32.wrap_i64 (local.get $s_v)))
      (local.set $s_i (i32.add (local.get $s_i) (i32.const 1)))
      (br $s_again)))
    (if (i64.ne (local.get $s_borrow) (i64.const 0)) (then unreachable))
    (block $s_norm (loop $s_nl
      (br_if $s_norm (i32.eqz (local.get $s_na)))
      (br_if $s_norm
        (i32.ne
          (i32.load (i32.add (i32.add (local.get $s_dst) (i32.const 4)) (i32.mul (i32.sub (local.get $s_na) (i32.const 1)) (i32.const 4))))
          (i32.const 0)))
      (local.set $s_na (i32.sub (local.get $s_na) (i32.const 1)))
      (br $s_nl)))
    (i32.store (local.get $s_dst) (local.get $s_na)))

  ;; Anexo B, §16. La rotación al agotar un mes siempre avanza.
  (global $ghostWeave i32 (i32.const 49300000))
  (global $ghostQuota i32 (i32.const 49330000))
  (func $legacyChooseEachDaySeparately (param $direction i32)
    (local $m i32) (local $t i32) (local $index i32) (local $tried i32)
    (local $addr i32) (local $capacity i32) (local $total i32)
    (local.set $m (global.get $s_MONTH_COUNT))
    (if (i32.gt_u (i32.sub (local.get $m) (i32.const 1)) (i32.const 46)) (then unreachable))
    (if (i32.gt_u (global.get $s_YEAR_LENGTH) (i32.const 5778)) (then unreachable))
    (if (i32.and (i32.ne (local.get $direction) (i32.const 1))
                 (i32.ne (local.get $direction) (i32.const -1))) (then unreachable))
    (loop $init
      (local.set $capacity (call $s_ws_len (local.get $index)))
      (if (i32.gt_u (i32.sub (local.get $capacity) (i32.const 1)) (i32.const 122)) (then unreachable))
      (local.set $total (i32.add (local.get $total) (local.get $capacity)))
      (i32.store (i32.add (global.get $ghostQuota) (i32.shl (local.get $index) (i32.const 2))) (local.get $capacity))
      (local.set $index (i32.add (local.get $index) (i32.const 1)))
      (br_if $init (i32.lt_u (local.get $index) (local.get $m))))
    (if (i32.ne (local.get $total) (global.get $s_YEAR_LENGTH)) (then unreachable))
    (call $s_copy (global.get $s_CUR) (global.get $s_FIRST))
    (loop $days
      (local.set $index (call $r_mod_small (global.get $s_CUR) (local.get $m)))
      (if (i32.eqz (local.get $index)) (then (local.set $index (local.get $m))))
      (local.set $index (i32.sub (local.get $index) (i32.const 1)))
      (local.set $tried (i32.const 0))
      (block $found (loop $rotate
        (local.set $addr (i32.add (global.get $ghostQuota) (i32.shl (local.get $index) (i32.const 2))))
        (br_if $found (i32.load (local.get $addr)))
        (local.set $tried (i32.add (local.get $tried) (i32.const 1)))
        (if (i32.ge_u (local.get $tried) (local.get $m)) (then unreachable))
        (local.set $index (i32.rem_u (i32.add (local.get $index) (i32.const 1)) (local.get $m)))
        (br $rotate)))
      (i32.store (i32.add (global.get $ghostWeave) (i32.shl (local.get $t) (i32.const 2)))
                 (i32.add (local.get $index) (i32.const 1)))
      (i32.store (local.get $addr) (i32.sub (i32.load (local.get $addr)) (i32.const 1)))
      (call $s_ring_step (global.get $s_CUR) (local.get $direction))
      (local.set $t (i32.add (local.get $t) (i32.const 1)))
      (br_if $days (i32.lt_u (local.get $t) (local.get $total)))))

  ;; PATCH24. Mantener el rango cronológico hasta la última posición.
  (func $weavingPatch (param $direction i32) (result i32)
    (local $pos i32) (local $same i32) (local $bytes i32)
    (call $legacyChooseEachDaySeparately (local.get $direction))
    (if (i32.ne (call $s_wf_unrank3 (global.get $s_RESULT)) (i32.const 1)) (then unreachable))
    (local.set $same (i32.const 1))
    (local.set $bytes (i32.shl (global.get $s_YEAR_LENGTH) (i32.const 2)))
    (block $done (loop $compare
      (br_if $done (i32.ge_u (local.get $pos) (local.get $bytes)))
      (if (i32.ne (i32.load (i32.add (global.get $ghostWeave) (local.get $pos)))
                  (i32.load (i32.add (global.get $s_WF_OUT) (local.get $pos))))
        (then (local.set $same (i32.const 0))))
      (local.set $pos (i32.add (local.get $pos) (i32.const 4)))
      (br $compare)))
    (if (local.get $same)
      (then (memory.copy (global.get $s_WF_OUT) (global.get $ghostWeave) (local.get $bytes))))
    (local.get $same))

  (func $weaveBySeal32
    (local $direction i32)
    (if (i32.eqz (call $s_len (global.get $s_N))) (then unreachable))
    (local.set $direction (call $ask (i32.const 4) (i32.const 32) (global.get $TMP4)))
    (call $s_copy (global.get $s_FIRST) (global.get $TMP4))
    (call $s_choose (global.get $s_FIRST) (local.get $direction) (global.get $s_N) (global.get $s_RESULT))
    (drop (call $weavingPatch (local.get $direction))))

  (func $s_wf_unrank3 (param $s_rank i32) (result i32)
    (local $s_a i32) (local $s_b i32) (local $s_R i32) (local $s_pos i32)
    (local $s_j i32) (local $s_rj i32) (local $s_qv i32) (local $s_sum i32)
    (local $s_sCur i32) (local $s_sPrev i32) (local $s_selected i32) (local $s_hOne i32)
    (local $s_searching i32)
    (if (i32.gt_u (global.get $s_YEAR_LENGTH) (i32.const 5778)) (then unreachable))
    (local.set $s_a (i32.const 0))
    (local.set $s_b (i32.const 0))
    (local.set $s_R (i32.const 0))
    (local.set $s_pos (i32.const 0))
    (call $s_from_u64 (global.get $s_WF_A) (i64.const 1))
    (local.set $s_j (i32.const 0))
    (block $s_zeroDone
      (loop $s_zeroLoop
        (br_if $s_zeroDone (i32.ge_u (local.get $s_j) (global.get $s_MONTH_COUNT)))
        (i32.store (i32.add (global.get $s_WF_REM) (i32.mul (local.get $s_j) (i32.const 4))) (i32.const 0))
        (local.set $s_j (i32.add (local.get $s_j) (i32.const 1)))
        (br $s_zeroLoop)))

    (block $s_allDone
      (loop $s_positions
        (br_if $s_allDone (i32.ge_u (local.get $s_pos) (global.get $s_YEAR_LENGTH)))
        ;; H[m,r]=1. Una vez abiertos todos los meses solo quedan los bloques
        ;; activos en orden de identificador. No reordenar por subconjuntos.
        (local.set $s_selected (i32.const -1))

        (if (i32.gt_u (local.get $s_R) (i32.const 0))
          (then
            (local.set $s_hOne (call $s_wf_is_one (call $s_wp_at (local.get $s_a) (i32.sub (local.get $s_R) (i32.const 1)))))
            (if (call $s_wf_is_one (global.get $s_WF_A))
              (then
                (call $s_ws_copy_fast
                  (global.get $s_WF_ACTIVE_TOTAL)
                  (call $s_wp_at (local.get $s_a) (i32.sub (local.get $s_R) (i32.const 1)))))
              (else
                (if (local.get $s_hOne)
                  (then (call $s_ws_copy_fast (global.get $s_WF_ACTIVE_TOTAL) (global.get $s_WF_A)))
                  (else
                    (call $s_ws_mul_fast
                      (global.get $s_WF_ACTIVE_TOTAL)
                      (call $s_wp_at (local.get $s_a) (i32.sub (local.get $s_R) (i32.const 1)))
                      (global.get $s_WF_A))))))

            (if (i32.gt_s (call $s_cmp (local.get $s_rank) (global.get $s_WF_ACTIVE_TOTAL)) (i32.const 0))
              (then
                (call $s_wf_sub_alias (local.get $s_rank) (local.get $s_rank) (global.get $s_WF_ACTIVE_TOTAL)))
              (else
                (local.set $s_sum (call $s_wf_build_prefix (local.get $s_b) (local.get $s_a)))
                (if (i32.ne (local.get $s_sum) (local.get $s_R)) (then unreachable))
                (call $s_ws_copy_fast (global.get $s_WF_BASE_BLOCK) (global.get $s_WF_ACTIVE_TOTAL))
                (if (i32.eqz (local.get $s_hOne))
                  (then (call $s_ws_copy_fast (global.get $s_WF_BASE_A) (global.get $s_WF_A))))
                (local.set $s_j (i32.sub (local.get $s_a) (i32.const 1)))
                (local.set $s_searching (i32.const 1))
                (block $s_searchDone
                  (loop $s_searchLoop
                    (br_if $s_searchDone (i32.eqz (local.get $s_searching)))
                    (if (i32.eq (local.get $s_j) (local.get $s_b))
                      (then
                        (local.set $s_selected (local.get $s_j))
                        (if (local.get $s_hOne)
                          (then (call $s_ws_copy_fast (global.get $s_WF_A) (global.get $s_WF_BASE_BLOCK)))
                          (else (call $s_ws_copy_fast (global.get $s_WF_A) (global.get $s_WF_BASE_A))))
                        (local.set $s_searching (i32.const 0)))
                      (else
                        (local.set $s_sCur
                          (i32.load (i32.add (global.get $s_WF_PREFIX) (i32.mul (local.get $s_j) (i32.const 4)))))
                        (local.set $s_sPrev
                          (i32.load
                            (i32.add
                              (global.get $s_WF_PREFIX)
                              (i32.mul (i32.sub (local.get $s_j) (i32.const 1)) (i32.const 4)))))
                        (call $s_ws_copy_fast (global.get $s_WF_CAND_BLOCK) (global.get $s_WF_BASE_BLOCK))
                        (call $s_wf_mul_small_alias
                          (global.get $s_WF_CAND_BLOCK) (global.get $s_WF_CAND_BLOCK) (local.get $s_sPrev))
                        (call $s_wf_div_small_alias
                          (global.get $s_WF_CAND_BLOCK) (global.get $s_WF_CAND_BLOCK)
                          (i32.sub (local.get $s_sCur) (i32.const 1)))
                        (if (i32.eqz (local.get $s_hOne))
                          (then
                            (call $s_ws_copy_fast (global.get $s_WF_CAND_A) (global.get $s_WF_BASE_A))
                            (call $s_wf_mul_small_alias
                              (global.get $s_WF_CAND_A) (global.get $s_WF_CAND_A) (local.get $s_sPrev))
                            (call $s_wf_div_small_alias
                              (global.get $s_WF_CAND_A) (global.get $s_WF_CAND_A)
                              (i32.sub (local.get $s_sCur) (i32.const 1)))))
                        (if (i32.gt_s (call $s_cmp (local.get $s_rank) (global.get $s_WF_CAND_BLOCK)) (i32.const 0))
                          (then
                            (call $s_wf_sub_alias (local.get $s_rank) (local.get $s_rank) (global.get $s_WF_CAND_BLOCK))
                            (local.set $s_selected (local.get $s_j))
                            (if (local.get $s_hOne)
                              (then
                                (call $s_ws_copy_fast (global.get $s_WF_A) (global.get $s_WF_BASE_BLOCK))
                                (call $s_wf_sub_alias (global.get $s_WF_A) (global.get $s_WF_A) (global.get $s_WF_CAND_BLOCK)))
                              (else
                                (call $s_ws_copy_fast (global.get $s_WF_A) (global.get $s_WF_BASE_A))
                                (call $s_wf_sub_alias (global.get $s_WF_A) (global.get $s_WF_A) (global.get $s_WF_CAND_A))))
                            (local.set $s_searching (i32.const 0)))
                          (else
                            (call $s_ws_copy_fast (global.get $s_WF_BASE_BLOCK) (global.get $s_WF_CAND_BLOCK))
                            (if (i32.eqz (local.get $s_hOne))
                              (then (call $s_ws_copy_fast (global.get $s_WF_BASE_A) (global.get $s_WF_CAND_A))))
                            (local.set $s_j (i32.sub (local.get $s_j) (i32.const 1)))))))
                    (br $s_searchLoop)))))))

        (if (i32.ge_s (local.get $s_selected) (i32.const 0))
          (then
            (if (i32.ge_u (local.get $s_pos) (i32.const 5778)) (then unreachable))
            (i32.store
              (i32.add (global.get $s_WF_OUT) (i32.mul (local.get $s_pos) (i32.const 4)))
              (i32.add (local.get $s_selected) (i32.const 1)))
            (local.set $s_rj
              (i32.load (i32.add (global.get $s_WF_REM) (i32.mul (local.get $s_selected) (i32.const 4)))))
            (local.set $s_rj (i32.sub (local.get $s_rj) (i32.const 1)))
            (i32.store
              (i32.add (global.get $s_WF_REM) (i32.mul (local.get $s_selected) (i32.const 4)))
              (local.get $s_rj))
            (local.set $s_R (i32.sub (local.get $s_R) (i32.const 1)))
            (if (i32.eqz (local.get $s_rj))
              (then
                (if (i32.ne (local.get $s_selected) (local.get $s_b)) (then unreachable))
                (local.set $s_b (i32.add (local.get $s_b) (i32.const 1))))))
          (else
            (if (i32.ge_u (local.get $s_a) (global.get $s_MONTH_COUNT)) (then unreachable))
            (local.set $s_qv (call $s_ws_len (local.get $s_a)))
            (if (i32.ge_u (local.get $s_pos) (i32.const 5778)) (then unreachable))
            (i32.store
              (i32.add (global.get $s_WF_OUT) (i32.mul (local.get $s_pos) (i32.const 4)))
              (i32.add (local.get $s_a) (i32.const 1)))
            (call $s_wf_mul_binom_inplace
              (global.get $s_WF_A)
              (i32.add (i32.add (local.get $s_R) (local.get $s_qv)) (i32.const -2))
              (i32.sub (local.get $s_qv) (i32.const 2)))
            (i32.store
              (i32.add (global.get $s_WF_REM) (i32.mul (local.get $s_a) (i32.const 4)))
              (i32.sub (local.get $s_qv) (i32.const 1)))
            (local.set $s_R (i32.add (local.get $s_R) (i32.sub (local.get $s_qv) (i32.const 1))))
            (local.set $s_a (i32.add (local.get $s_a) (i32.const 1)))))

        (local.set $s_pos (i32.add (local.get $s_pos) (i32.const 1)))
        (br $s_positions)))

    (if (i32.or
          (i32.ne (local.get $s_a) (global.get $s_MONTH_COUNT))
          (i32.or (i32.ne (local.get $s_b) (global.get $s_MONTH_COUNT)) (i32.ne (local.get $s_R) (i32.const 0))))
      (then unreachable))
    (if (i32.eqz (call $s_wf_is_one (local.get $s_rank))) (then unreachable))
    (i32.const 1))

  (global $s_CT_SLOTS_A i32 (i32.const 49040000))

  (global $s_CT_SLOTS_B i32 (i32.const 49064000))

  (global $s_CT_Q i32 (i32.const 1040000))

  (global $s_CT_R i32 (i32.const 1044416))

  (global $s_CT_TMP i32 (i32.const 1048832))

  (global $s_CT_TOTAL i32 (i32.const 1053248))

  (global $s_CT_COUNT0 i32 (i32.const 1057664))

  (global $s_CT_PREFIX_BASE i32 (i32.const 1100000))

  (func $s_ct_prefix_at (param $s_j i32) (result i32)
    (i32.add (global.get $s_CT_PREFIX_BASE) (i32.mul (local.get $s_j) (global.get $s_CELL))))

  (func $s_ct_divmod_q_bounded (param $s_q i32) (param $s_r i32) (param $s_n i32) (param $s_d i32)
    (local $s_shift i32)
    (if (i32.eqz (call $s_len (local.get $s_d))) (then unreachable))
    (call $s_zero (local.get $s_q))
    (call $s_copy (local.get $s_r) (local.get $s_n))
    (if (i32.lt_s (call $s_cmp (local.get $s_r) (local.get $s_d)) (i32.const 0)) (then (return)))
    (local.set $s_shift (i32.sub (call $s_bitlen (local.get $s_r)) (call $s_bitlen (local.get $s_d))))
    (if (i32.gt_u (local.get $s_shift) (i32.const 2048)) (then unreachable))
    (block $s_done
      (loop $s_again
        (call $s_shift_left_bits (global.get $s_SHIFTED) (local.get $s_d) (local.get $s_shift))
        (if (i32.ge_s (call $s_cmp (local.get $s_r) (global.get $s_SHIFTED)) (i32.const 0))
          (then
            (call $s_sub (local.get $s_r) (local.get $s_r) (global.get $s_SHIFTED))
            (call $s_set_bit (local.get $s_q) (local.get $s_shift))))
        (br_if $s_done (i32.eqz (local.get $s_shift)))
        (local.set $s_shift (i32.sub (local.get $s_shift) (i32.const 1)))
        (br $s_again))))

  (func $s_ct_build_prefix_products (param $s_b i32)
    (local $s_j i32) (local $s_s i32) (local $s_rj i32)
    (local.set $s_j (local.get $s_b))
    (local.set $s_s (i32.const 0))
    (block $s_done
      (loop $s_again
        (br_if $s_done (i32.ge_u (local.get $s_j) (global.get $s_MONTH_COUNT)))
        (local.set $s_rj
          (i32.load (i32.add (global.get $s_WF_REM) (i32.mul (local.get $s_j) (i32.const 4)))))
        (local.set $s_s (i32.add (local.get $s_s) (local.get $s_rj)))
        (if (i32.eq (local.get $s_j) (local.get $s_b))
          (then
            (call $s_from_u64 (call $s_ct_prefix_at (local.get $s_j)) (i64.const 1)))
          (else
            (call $s_copy
              (call $s_ct_prefix_at (local.get $s_j))
              (call $s_ct_prefix_at (i32.sub (local.get $s_j) (i32.const 1))))
            (call $s_wf_mul_binom_inplace
              (call $s_ct_prefix_at (local.get $s_j))
              (i32.sub (local.get $s_s) (i32.const 1))
              (i32.sub (local.get $s_rj) (i32.const 1)))))
        (local.set $s_j (i32.add (local.get $s_j) (i32.const 1)))
        (br $s_again))))

  (func $s_ct_finish_closure
    (param $s_rank i32) (param $s_b i32) (param $s_R i32) (param $s_pos i32)
    (result i32)
    (local $s_slotBase i32) (local $s_nextBase i32) (local $s_swap i32)
    (local $s_slotCount i32) (local $s_nextCount i32)
    (local $s_i i32) (local $s_K i32) (local $s_rK i32)
    (local $s_nBits i32) (local $s_ones i32) (local $s_left i32)
    (local $s_actualPos i32) (local $s_lower i32)

    (if (i32.ne (local.get $s_R) (i32.sub (global.get $s_YEAR_LENGTH) (local.get $s_pos))) (then unreachable))
    (call $s_ct_build_prefix_products (local.get $s_b))
    (if (i32.ne (call $s_cmp (local.get $s_rank) (global.get $s_WF_A)) (i32.const 0))
      (then
        ;; El rango puede ser menor que A, pero nunca mayor.
        (if (i32.gt_s (call $s_cmp (local.get $s_rank) (global.get $s_WF_A)) (i32.const 0))
          (then unreachable))))

    ;; Las ranuras disponibles son precisamente el sufijo todavía no escrito.
    (local.set $s_slotBase (global.get $s_CT_SLOTS_A))
    (local.set $s_nextBase (global.get $s_CT_SLOTS_B))
    (local.set $s_slotCount (local.get $s_R))
    (if (i32.gt_u (local.get $s_slotCount) (i32.const 5778)) (then unreachable))
    (local.set $s_i (i32.const 0))
    (block $s_sd
      (loop $s_sl
        (br_if $s_sd (i32.ge_u (local.get $s_i) (local.get $s_slotCount)))
        (if (i32.ge_u (local.get $s_i) (i32.const 5778)) (then unreachable))
        (i32.store
          (i32.add (local.get $s_slotBase) (i32.mul (local.get $s_i) (i32.const 4)))
          (i32.add (local.get $s_pos) (local.get $s_i)))
        (local.set $s_i (i32.add (local.get $s_i) (i32.const 1)))
        (br $s_sl)))

    (local.set $s_K (i32.sub (global.get $s_MONTH_COUNT) (i32.const 1)))
    (block $s_kd
      (loop $s_kl
        (br_if $s_kd (i32.le_s (local.get $s_K) (local.get $s_b)))
        (local.set $s_rK
          (i32.load (i32.add (global.get $s_WF_REM) (i32.mul (local.get $s_K) (i32.const 4)))))
        (if (i32.eqz (local.get $s_rK)) (then unreachable))
        (local.set $s_lower (call $s_ct_prefix_at (i32.sub (local.get $s_K) (i32.const 1))))

        ;; q=floor((rank-1)/A_lower), r=(rank-1) mod A_lower.
        (call $s_copy (global.get $s_CT_TMP) (local.get $s_rank))
        (call $s_sub_small (global.get $s_CT_TMP) (global.get $s_CT_TMP) (i32.const 1))
        (call $s_ct_divmod_q_bounded
          (global.get $s_CT_Q) (global.get $s_CT_R) (global.get $s_CT_TMP) (local.get $s_lower))
        (call $s_copy (local.get $s_rank) (global.get $s_CT_R))
        (call $s_add_small (local.get $s_rank) (local.get $s_rank) (i32.const 1))

        ;; El último hueco disponible es obligatoriamente K.
        (local.set $s_actualPos
          (i32.load
            (i32.add
              (local.get $s_slotBase)
              (i32.mul (i32.sub (local.get $s_slotCount) (i32.const 1)) (i32.const 4)))))
        (if (i32.ge_u (local.get $s_actualPos) (i32.const 5778)) (then unreachable))
        (i32.store
          (i32.add (global.get $s_WF_OUT) (i32.mul (local.get $s_actualPos) (i32.const 4)))
          (i32.add (local.get $s_K) (i32.const 1)))

        (local.set $s_nBits (i32.sub (local.get $s_slotCount) (i32.const 1)))
        (local.set $s_ones (i32.sub (local.get $s_rK) (i32.const 1)))
        (call $s_from_u64 (global.get $s_CT_TOTAL) (i64.const 1))
        (call $s_wf_mul_binom_inplace (global.get $s_CT_TOTAL) (local.get $s_nBits) (local.get $s_ones))
        (if (i32.ge_s (call $s_cmp (global.get $s_CT_Q) (global.get $s_CT_TOTAL)) (i32.const 0))
          (then unreachable))

        (local.set $s_i (i32.const 0))
        (local.set $s_nextCount (i32.const 0))
        (block $s_bitsDone
          (loop $s_bits
            (br_if $s_bitsDone (i32.ge_u (local.get $s_i) (local.get $s_nBits)))
            (local.set $s_left (i32.sub (local.get $s_nBits) (local.get $s_i)))
            (local.set $s_actualPos
              (i32.load (i32.add (local.get $s_slotBase) (i32.mul (local.get $s_i) (i32.const 4)))))
            (if (i32.eqz (local.get $s_ones))
              (then
                ;; Solo quedan ceros: todas estas ranuras pertenecen a la familia inferior.
                (if (i32.ge_u (local.get $s_nextCount) (i32.const 5778)) (then unreachable))
                (i32.store
                  (i32.add (local.get $s_nextBase) (i32.mul (local.get $s_nextCount) (i32.const 4)))
                  (local.get $s_actualPos))
                (local.set $s_nextCount (i32.add (local.get $s_nextCount) (i32.const 1))))
              (else
                ;; count0=C(left-1,ones)=total*(left-ones)/left.
                (call $s_copy (global.get $s_CT_COUNT0) (global.get $s_CT_TOTAL))
                (call $s_wf_mul_small_alias
                  (global.get $s_CT_COUNT0) (global.get $s_CT_COUNT0)
                  (i32.sub (local.get $s_left) (local.get $s_ones)))
                (call $s_wf_div_small_alias
                  (global.get $s_CT_COUNT0) (global.get $s_CT_COUNT0) (local.get $s_left))
                (if (i32.lt_s (call $s_cmp (global.get $s_CT_Q) (global.get $s_CT_COUNT0)) (i32.const 0))
                  (then
                    ;; Bit 0: este hueco queda para meses inferiores.
                    (call $s_copy (global.get $s_CT_TOTAL) (global.get $s_CT_COUNT0))
                    (if (i32.ge_u (local.get $s_nextCount) (i32.const 5778)) (then unreachable))
                    (i32.store
                      (i32.add (local.get $s_nextBase) (i32.mul (local.get $s_nextCount) (i32.const 4)))
                      (local.get $s_actualPos))
                    (local.set $s_nextCount (i32.add (local.get $s_nextCount) (i32.const 1))))
                  (else
                    ;; Bit 1: se salta todo el bloque 0 y el hueco recibe K.
                    (call $s_sub (global.get $s_CT_Q) (global.get $s_CT_Q) (global.get $s_CT_COUNT0))
                    (call $s_sub (global.get $s_CT_TOTAL) (global.get $s_CT_TOTAL) (global.get $s_CT_COUNT0))
                    (if (i32.ge_u (local.get $s_actualPos) (i32.const 5778)) (then unreachable))
                    (i32.store
                      (i32.add (global.get $s_WF_OUT) (i32.mul (local.get $s_actualPos) (i32.const 4)))
                      (i32.add (local.get $s_K) (i32.const 1)))
                    (local.set $s_ones (i32.sub (local.get $s_ones) (i32.const 1)))))))
            (local.set $s_i (i32.add (local.get $s_i) (i32.const 1)))
            (br $s_bits)))

        (if (i32.ne (local.get $s_nextCount) (i32.sub (local.get $s_slotCount) (local.get $s_rK)))
          (then unreachable))
        (local.set $s_slotCount (local.get $s_nextCount))
        (local.set $s_swap (local.get $s_slotBase))
        (local.set $s_slotBase (local.get $s_nextBase))
        (local.set $s_nextBase (local.get $s_swap))
        (local.set $s_K (i32.sub (local.get $s_K) (i32.const 1)))
        (br $s_kl)))

    ;; Solo queda el mes b; ocupa todas las ranuras inferiores restantes.
    (local.set $s_i (i32.const 0))
    (block $s_fd
      (loop $s_fl
        (br_if $s_fd (i32.ge_u (local.get $s_i) (local.get $s_slotCount)))
        (local.set $s_actualPos
          (i32.load (i32.add (local.get $s_slotBase) (i32.mul (local.get $s_i) (i32.const 4)))))
        (if (i32.ge_u (local.get $s_actualPos) (i32.const 5778)) (then unreachable))
        (i32.store
          (i32.add (global.get $s_WF_OUT) (i32.mul (local.get $s_actualPos) (i32.const 4)))
          (i32.add (local.get $s_b) (i32.const 1)))
        (local.set $s_i (i32.add (local.get $s_i) (i32.const 1)))
        (br $s_fl)))
    (if (i32.eqz (call $s_wf_is_one (local.get $s_rank))) (then unreachable))
    (i32.const 1))

  (global $s_FI_REMAIN i32 (i32.const 46000000))

  (global $s_FI_CUTLET_NAMES i32 (i32.const 46001000))

  (global $s_FI_MONTH_NAMES i32 (i32.const 46002000))

  (global $s_FI_PARTITION i32 (i32.const 46003000))

  (global $s_GATE_OFFSETS i32 (i32.const 46003400))

  (global $s_FI_BLOCK i32 (i32.const 46004000))

  (global $s_FI_RANK i32 (i32.const 46008416))

  (func $s_fi_falling_factorial (param $s_n i32) (param $s_k i32) (param $s_dst i32)
    (local $s_j i32)
    (call $s_from_u64 (local.get $s_dst) (i64.const 1))
    (local.set $s_j (i32.const 0))
    (block $s_done (loop $s_again
      (br_if $s_done (i32.ge_u (local.get $s_j) (local.get $s_k)))
      (call $s_mul_small (local.get $s_dst) (local.get $s_dst) (i32.sub (local.get $s_n) (local.get $s_j)))
      (local.set $s_j (i32.add (local.get $s_j) (i32.const 1)))
      (br $s_again))))

  ;; Partes positivas del legado sin imponer el paso por una puerta interior.
  (func $legacyPositiveCompositions (param $g i32) (param $k i32) (param $dst i32)
    (call $s_binomial (i32.sub (local.get $g) (i32.const 1))
                      (i32.sub (local.get $k) (i32.const 1)) (local.get $dst)))

  ;; PATCH21. El legado olvida el corte que exige el día de cálculo.
  ;; Si falta un corte interior, fijarlo deja G−2 posiciones libres para
  ;; K−2 cortes. Si ya se visitó o no se exige, se usa la familia completa.
  (func $s_fi_cutlet_suffix_count
    (param $s_rem i32) (param $s_slots i32) (param $s_cumulative i32)
    (param $s_hit i32) (param $s_required i32) (param $s_dst i32)
    (local $s_offset i32)
    (if (i32.eqz (local.get $s_slots))
      (then
        (if (i32.and
              (i32.eqz (local.get $s_rem))
              (i32.or (i32.lt_s (local.get $s_required) (i32.const 0)) (local.get $s_hit)))
          (then (call $s_from_u64 (local.get $s_dst) (i64.const 1)))
          (else (call $s_zero (local.get $s_dst))))
        (return)))
    (if (i32.lt_s (local.get $s_rem) (local.get $s_slots))
      (then (call $s_zero (local.get $s_dst)) (return)))
    (if (i32.or (i32.lt_s (local.get $s_required) (i32.const 0)) (local.get $s_hit))
      (then
        (call $legacyPositiveCompositions (local.get $s_rem) (local.get $s_slots) (local.get $s_dst))
        (return)))
    (local.set $s_offset (i32.sub (local.get $s_required) (local.get $s_cumulative)))
    (if (i32.or (i32.le_s (local.get $s_offset) (i32.const 0)) (i32.ge_s (local.get $s_offset) (local.get $s_rem)))
      (then (call $s_zero (local.get $s_dst)) (return)))
    (if (i32.lt_u (local.get $s_slots) (i32.const 2))
      (then (call $s_zero (local.get $s_dst)) (return)))
    (call $legacyPositiveCompositions (i32.sub (local.get $s_rem) (i32.const 1)) (i32.sub (local.get $s_slots) (i32.const 1)) (local.get $s_dst)))

  ;; El generador antiguo consume primero el dígito menos significativo.
  ;; Permite repeticiones y no elimina los nombres que ya han aparecido.
  (func $legacyNameRowWithRepeats (param $n i32) (param $k i32) (param $rank i32) (param $out i32)
    (local $i i32) (local $j i32) (local $r i64) (local $v i64)
    (if (i32.or (i32.eqz (local.get $n)) (i32.gt_u (local.get $k) (local.get $n))) (then unreachable))
    (call $s_sub_small (global.get $s_Q) (local.get $rank) (i32.const 1))
    (block $done (loop $digits
      (br_if $done (i32.ge_u (local.get $i) (local.get $k)))
      (local.set $r (i64.const 0))
      (local.set $j (call $s_len (global.get $s_Q)))
      (block $next (loop $divide
        (br_if $next (i32.eqz (local.get $j)))
        (local.set $j (i32.sub (local.get $j) (i32.const 1)))
        (local.set $v (i64.add (i64.shl (local.get $r) (i64.const 30))
          (i64.extend_i32_u (call $s_limb (global.get $s_Q) (local.get $j)))))
        (local.set $r (i64.rem_u (local.get $v) (i64.extend_i32_u (local.get $n))))
        (call $s_set_limb (global.get $s_Q) (local.get $j)
          (i32.wrap_i64 (i64.div_u (local.get $v) (i64.extend_i32_u (local.get $n)))))
        (br $divide)))
      (call $s_normalize (global.get $s_Q))
      (i32.store (i32.add (local.get $out) (i32.shl (local.get $i) (i32.const 2)))
                 (i32.add (i32.wrap_i64 (local.get $r)) (i32.const 1)))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $digits))))

  ;; PATCH22. Una fila sin duplicados también puede tener un orden falso.
  ;; Comparar todos los índices antes de permitir la copia de la fila antigua.
  (global $legacyNameBuffer i32 (i32.const 46110000))
  (func $namesAfterComparison (param $n i32) (param $k i32) (param $rank i32) (param $out i32) (result i32)
    (local $i i32) (local $same i32) (local $offset i32)
    (if (i32.or (i32.gt_u (local.get $n) (i32.const 47)) (i32.gt_u (local.get $k) (local.get $n))) (then unreachable))
    (call $legacyNameRowWithRepeats (local.get $n) (local.get $k) (local.get $rank) (global.get $legacyNameBuffer))
    (call $s_fi_unrank_names (local.get $n) (local.get $k) (local.get $rank) (local.get $out))
    (local.set $same (i32.const 1))
    (block $checked (loop $check
      (br_if $checked (i32.ge_u (local.get $i) (local.get $k)))
      (local.set $offset (i32.shl (local.get $i) (i32.const 2)))
      (if (i32.ne (i32.load (i32.add (global.get $legacyNameBuffer) (local.get $offset)))
                  (i32.load (i32.add (local.get $out) (local.get $offset))))
        (then (local.set $same (i32.const 0))))
      (local.set $i (i32.add (local.get $i) (i32.const 1))) (br $check)))
    (if (local.get $same)
      (then
        (memory.copy (local.get $out) (global.get $legacyNameBuffer) (i32.shl (local.get $k) (i32.const 2)))))
    (local.get $same))

  (func $s_fi_unrank_names (param $s_master i32) (param $s_k i32) (param $s_rank i32) (param $s_out i32)
    (local $s_i i32) (local $s_pos i32) (local $s_remain i32) (local $s_suffix i32)
    (local $s_cand i32) (local $s_j i32)
    (local.set $s_i (i32.const 0))
    (block $s_idone (loop $s_init
      (br_if $s_idone (i32.ge_u (local.get $s_i) (local.get $s_master)))
      (i32.store (i32.add (global.get $s_FI_REMAIN) (i32.mul (local.get $s_i) (i32.const 4))) (i32.add (local.get $s_i) (i32.const 1)))
      (local.set $s_i (i32.add (local.get $s_i) (i32.const 1))) (br $s_init)))
    (local.set $s_remain (local.get $s_master)) (local.set $s_pos (i32.const 0))
    (block $s_done (loop $s_positions
      (br_if $s_done (i32.ge_u (local.get $s_pos) (local.get $s_k)))
      (local.set $s_suffix (i32.sub (i32.sub (local.get $s_k) (local.get $s_pos)) (i32.const 1)))
      (call $s_fi_falling_factorial (i32.sub (local.get $s_remain) (i32.const 1)) (local.get $s_suffix) (global.get $s_FI_BLOCK))
      (local.set $s_cand (i32.const 0))
      (block $s_picked (loop $s_choices
        (br_if $s_picked (i32.ge_u (local.get $s_cand) (local.get $s_remain)))
        (if (i32.gt_s (call $s_cmp (local.get $s_rank) (global.get $s_FI_BLOCK)) (i32.const 0))
          (then (call $s_sub (local.get $s_rank) (local.get $s_rank) (global.get $s_FI_BLOCK)))
          (else
            (i32.store (i32.add (local.get $s_out) (i32.mul (local.get $s_pos) (i32.const 4)))
              (i32.load (i32.add (global.get $s_FI_REMAIN) (i32.mul (local.get $s_cand) (i32.const 4)))))
            (local.set $s_j (local.get $s_cand))
            (block $s_sdone (loop $s_shift
              (br_if $s_sdone (i32.ge_u (i32.add (local.get $s_j) (i32.const 1)) (local.get $s_remain)))
              (i32.store (i32.add (global.get $s_FI_REMAIN) (i32.mul (local.get $s_j) (i32.const 4)))
                (i32.load (i32.add (global.get $s_FI_REMAIN) (i32.mul (i32.add (local.get $s_j) (i32.const 1)) (i32.const 4)))))
              (local.set $s_j (i32.add (local.get $s_j) (i32.const 1))) (br $s_shift)))
            (local.set $s_remain (i32.sub (local.get $s_remain) (i32.const 1)))
            (br $s_picked)))
        (local.set $s_cand (i32.add (local.get $s_cand) (i32.const 1))) (br $s_choices)))
      (local.set $s_pos (i32.add (local.get $s_pos) (i32.const 1))) (br $s_positions))))

  (global $s_STRUCTURE i32 (i32.const 46100000))

  (global $s_RESULT_RECORD i32 (i32.const 46100100))

  (func $s_rank_small (param $p i32) (result i32)
    (if (i32.ne (call $s_len (local.get $p)) (i32.const 1)) (then unreachable))
    (call $s_limb (local.get $p) (i32.const 0)))

  (func $s_select_family
    (param $bowl i32) (param $seal i32) (param $familyCount i32) (param $dst i32)
    (local $direction i32)
    (if (i32.eqz (call $s_len (local.get $familyCount))) (then unreachable))
    (local.set $direction (call $ask (local.get $bowl) (local.get $seal) (global.get $TMP4)))
    (call $s_copy (global.get $s_FIRST) (global.get $TMP4))
    (call $s_choose (global.get $s_FIRST) (local.get $direction) (local.get $familyCount) (local.get $dst)))

  (func $s_build_cutlet_partition
    (param $G i32) (param $K i32) (param $required i32) (param $rank i32)
    (local $rem i32) (local $slots i32) (local $cum i32) (local $hit i32)
    (local $pos i32) (local $x i32) (local $maxx i32) (local $nc i32) (local $nh i32)
    (local.set $rem (local.get $G))
    (local.set $slots (local.get $K))
    (local.set $cum (i32.const 0))
    (local.set $hit (i32.const 0))
    (local.set $pos (i32.const 0))
    (block $done
      (loop $positions
        (br_if $done (i32.eqz (local.get $slots)))
        (local.set $maxx (i32.sub (local.get $rem) (i32.sub (local.get $slots) (i32.const 1))))
        (local.set $x (i32.const 1))
        (block $picked
          (loop $choices
            (br_if $picked (i32.gt_u (local.get $x) (local.get $maxx)))
            (local.set $nc (i32.add (local.get $cum) (local.get $x)))
            (local.set $nh (local.get $hit))
            (if (i32.and
                  (i32.and (i32.ge_s (local.get $required) (i32.const 0)) (i32.eqz (local.get $hit)))
                  (i32.eq (local.get $nc) (local.get $required)))
              (then (local.set $nh (i32.const 1))))
            (if (i32.and
                  (i32.and (i32.ge_s (local.get $required) (i32.const 0)) (i32.eqz (local.get $hit)))
                  (i32.gt_s (local.get $nc) (local.get $required)))
              (then
                (local.set $x (i32.add (local.get $x) (i32.const 1)))
                (br $choices)))
            (call $s_fi_cutlet_suffix_count
              (i32.sub (local.get $rem) (local.get $x))
              (i32.sub (local.get $slots) (i32.const 1))
              (local.get $nc) (local.get $nh) (local.get $required)
              (global.get $s_FI_BLOCK))
            (if (i32.gt_s (call $s_cmp (local.get $rank) (global.get $s_FI_BLOCK)) (i32.const 0))
              (then (call $s_sub (local.get $rank) (local.get $rank) (global.get $s_FI_BLOCK)))
              (else
                (i32.store
                  (i32.add (global.get $s_FI_PARTITION) (i32.mul (local.get $pos) (i32.const 4)))
                  (local.get $x))
                (local.set $rem (i32.sub (local.get $rem) (local.get $x)))
                (local.set $slots (i32.sub (local.get $slots) (i32.const 1)))
                (local.set $cum (local.get $nc))
                (local.set $hit (local.get $nh))
                (local.set $pos (i32.add (local.get $pos) (i32.const 1)))
                (br $picked)))
            (local.set $x (i32.add (local.get $x) (i32.const 1)))
            (br $choices)))
        (if (i32.gt_u (local.get $x) (local.get $maxx)) (then unreachable))
        (br $positions)))
    (if (i32.ne (local.get $rem) (i32.const 0)) (then unreachable))
    (if (i32.and (i32.ge_s (local.get $required) (i32.const 0)) (i32.eqz (local.get $hit))) (then unreachable)))

  (func $s_prepare_gate_offsets_and_required
    (param $cDay i32) (param $year i32) (param $G i32) (param $L i32) (result i32)
    (local $idx i32) (local $day i32) (local $off i32) (local $j i32)
    (local $gap i32) (local $required i32)
    (local.set $idx (call $w_copy (call $year_open_idx (local.get $year))))
    (local.set $day (call $w_copy (call $year_open_day (local.get $year))))
    (local.set $off (i32.const 0))
    (local.set $required (i32.const -1))
    (i32.store (global.get $s_GATE_OFFSETS) (i32.const 0))
    (local.set $j (i32.const 0))
    (block $done
      (loop $walk
        (br_if $done (i32.ge_u (local.get $j) (local.get $G)))
        (local.set $gap (call $forward_gap_for_index (local.get $idx)))
        (call $w_add_small_signed_inplace (local.get $idx) (i32.const 1))
        (call $w_add_small_signed_inplace (local.get $day) (local.get $gap))
        (local.set $off (i32.add (local.get $off) (local.get $gap)))
        (local.set $j (i32.add (local.get $j) (i32.const 1)))
        (i32.store
          (i32.add (global.get $s_GATE_OFFSETS) (i32.mul (local.get $j) (i32.const 4)))
          (local.get $off))
        (if (i32.and
              (i32.lt_u (local.get $j) (local.get $G))
              (i32.eqz (call $w_cmp (local.get $day) (local.get $cDay))))
          (then (local.set $required (local.get $j))))
        (br $walk)))
    (if (i32.ne (local.get $off) (local.get $L)) (then unreachable))
    (local.get $required))

  (func $oldStructureSauce (param $cDay i32) (param $originalTargetDay i32)
    (call $sauce_wide (local.get $cDay) (local.get $originalTargetDay)))

  ;; PATCH20. La salsa inicial dependía de la fecha consultada. Se ejecuta
  ;; siempre y se sustituye antes de elegir si esa fecha no abre el año.
  (func $structureSaucePatch (param $cDay i32) (param $originalTargetDay i32) (param $year i32)
    (local $firstDay i32) (local $mark i32)
    (call $oldStructureSauce (local.get $cDay) (local.get $originalTargetDay))
    (local.set $mark (global.get $W_HEAP))
    (local.set $firstDay (call $w_copy (call $year_open_day (local.get $year))))
    (call $w_add_small_signed_inplace (local.get $firstDay) (i32.const 1))
    (if (call $w_cmp (local.get $originalTargetDay) (local.get $firstDay))
      (then (call $sauce_wide (local.get $cDay) (local.get $firstDay))))
    (global.set $W_HEAP (local.get $mark)))

  (func $build_year_structure_wide
    (param $cDay i32) (param $year i32) (param $originalTargetDay i32) (result i32)
    (local $G i32) (local $L i32) (local $required i32)
    (local $candidateCount i32) (local $cutletCount i32)
    (local $minMonths i32) (local $maxMonths i32) (local $monthCount i32)
    (local $i i32)

    ;; Fase cero mantiene el recorrido histórico completo para los llamadores
    ;; antiguos. El despachador avanza una fase por vez por las mismas instrucciones.
    (local $fase i32)
    (local.set $fase (global.get $faseArmado))
    (local.set $G (i32.load offset=112 (global.get $ctx)))
    (local.set $L (i32.load offset=116 (global.get $ctx)))
    (local.set $required (i32.load offset=120 (global.get $ctx)))
    (local.set $cutletCount (i32.load offset=124 (global.get $ctx)))
    (local.set $monthCount (i32.load offset=128 (global.get $ctx)))
    (if (i32.or (i32.eqz (local.get $fase)) (i32.eq (local.get $fase) (i32.const 30))) (then
        (call $s_init_constants)
        (local.set $G (call $w_diff_small_owned (call $year_close_idx (local.get $year)) (call $year_open_idx (local.get $year))))
        (local.set $L (call $w_diff_small_owned (call $year_close_day (local.get $year)) (call $year_open_day (local.get $year))))
        (if (i32.or (i32.lt_u (local.get $G) (i32.const 6)) (i32.or (i32.lt_u (local.get $L) (i32.const 252)) (i32.gt_u (local.get $L) (i32.const 5778)))) (then unreachable))

        ;; La comprobación de frontera y los desplazamientos de puerta se materializan antes de fijar la salsa de estructura.
        (local.set $required
          (call $s_prepare_gate_offsets_and_required
            (local.get $cDay) (local.get $year) (local.get $G) (local.get $L)))
        (call $structureSaucePatch (local.get $cDay) (local.get $originalTargetDay) (local.get $year))
        (i32.store offset=112 (global.get $ctx) (local.get $G))
        (i32.store offset=116 (global.get $ctx) (local.get $L))
        (i32.store offset=120 (global.get $ctx) (local.get $required))
        (i32.store offset=124 (global.get $ctx) (local.get $cutletCount))
        (i32.store offset=128 (global.get $ctx) (local.get $monthCount))
        (if (local.get $fase) (then (return (i32.const 0))))
    ))
    (if (i32.or (i32.eqz (local.get $fase)) (i32.eq (local.get $fase) (i32.const 40))) (then
        ;; Número de chuletas: 6..min(17,G), sello 20 en la vasija 2.
        (local.set $candidateCount (i32.const 0))
        (local.set $i (i32.const 6))
        (loop $enumerar
          (if (i32.le_u (local.get $i) (local.get $G)) (then
            (i32.store (i32.add (i32.const 35000) (i32.shl (local.get $candidateCount) (i32.const 2))) (local.get $i))
            (local.set $candidateCount (i32.add (local.get $candidateCount) (i32.const 1)))))
          (local.set $i (i32.add (local.get $i) (i32.const 1)))
          (br_if $enumerar (i32.lt_u (local.get $i) (i32.const 18))))
        (call $s_from_u64 (global.get $s_N) (i64.extend_i32_u (local.get $candidateCount)))
        (call $s_select_family (i32.const 2) (i32.const 20) (global.get $s_N) (global.get $s_RESULT))
        (local.set $cutletCount (i32.load (i32.add (i32.const 34996) (i32.shl (call $s_rank_small (global.get $s_RESULT)) (i32.const 2)))))

        ;; Partición de huecos de puerta, sello 21 en la vasija 2.
        (call $s_fi_cutlet_suffix_count
          (local.get $G) (local.get $cutletCount) (i32.const 0) (i32.const 0)
          (local.get $required) (global.get $s_N))
        (call $s_select_family (i32.const 2) (i32.const 21) (global.get $s_N) (global.get $s_FI_RANK))
        (call $s_build_cutlet_partition (local.get $G) (local.get $cutletCount) (local.get $required) (global.get $s_FI_RANK))

        ;; Nombres distintos de chuletas, sello 22 en la vasija 5.
        (call $s_fi_falling_factorial (i32.const 17) (local.get $cutletCount) (global.get $s_N))
        (call $s_select_family (i32.const 5) (i32.const 22) (global.get $s_N) (global.get $s_FI_RANK))
        (drop (call $namesAfterComparison (i32.const 17) (local.get $cutletCount) (global.get $s_FI_RANK) (global.get $s_FI_CUTLET_NAMES)))

        (call $validarNombres (global.get $s_FI_CUTLET_NAMES) (local.get $cutletCount) (i32.const 17))
        (call $comprobarParticion (local.get $cutletCount) (local.get $G) (local.get $required))
        (i32.store offset=112 (global.get $ctx) (local.get $G))
        (i32.store offset=116 (global.get $ctx) (local.get $L))
        (i32.store offset=120 (global.get $ctx) (local.get $required))
        (i32.store offset=124 (global.get $ctx) (local.get $cutletCount))
        (i32.store offset=128 (global.get $ctx) (local.get $monthCount))
        (if (local.get $fase) (then (return (i32.const 0))))
    ))
    (if (i32.or (i32.eqz (local.get $fase)) (i32.eq (local.get $fase) (i32.const 50))) (then
        ;; Número de meses y longitudes, ambos con la misma salsa de estructura.
        (local.set $minMonths (i32.div_u (i32.add (local.get $L) (i32.const 122)) (i32.const 123)))
        (local.set $maxMonths (i32.div_u (local.get $L) (i32.const 4)))
        (if (i32.gt_u (local.get $maxMonths) (i32.const 47)) (then (local.set $maxMonths (i32.const 47))))
        (if (i32.or (i32.lt_u (local.get $minMonths) (i32.const 3)) (i32.gt_u (local.get $minMonths) (local.get $maxMonths))) (then unreachable))
        (local.set $candidateCount (i32.add (i32.sub (local.get $maxMonths) (local.get $minMonths)) (i32.const 1)))
        (call $s_from_u64 (global.get $s_N) (i64.extend_i32_u (local.get $candidateCount)))
        (call $s_select_family (i32.const 3) (i32.const 30) (global.get $s_N) (global.get $s_RESULT))
        (local.set $monthCount (i32.add (i32.sub (local.get $minMonths) (i32.const 1)) (call $s_rank_small (global.get $s_RESULT))))
        (global.set $s_MONTH_COUNT (local.get $monthCount))
        (global.set $s_YEAR_LENGTH (local.get $L))

        (call $VirtualLegacyListCount (local.get $L) (local.get $monthCount) (global.get $s_N))
        (call $s_select_family (i32.const 3) (i32.const 31) (global.get $s_N) (global.get $s_BC_RANK))
        ;; La extracción consume el rango. Guardarlo antes de la primera lectura.
        (call $s_copy (i32.const 42000) (global.get $s_BC_RANK))
        (call $VirtualLegacyListItemAt1 (local.get $L) (local.get $monthCount) (global.get $s_BC_RANK))
        (memory.copy (i32.const 35200) (global.get $s_LENGTHS) (i32.shl (local.get $monthCount) (i32.const 2)))
        (call $VirtualLegacyListItemAt1 (local.get $L) (local.get $monthCount) (i32.const 42000))
        (call $comprobarVector (i32.const 35200) (global.get $s_LENGTHS) (i32.shl (local.get $monthCount) (i32.const 2)))
        (memory.copy (global.get $s_LENGTHS) (i32.const 35200) (i32.shl (local.get $monthCount) (i32.const 2)))
        ;; Descartar la tabla antes de comenzar el tejido en reservas separadas.
        (call $vlRelease)
        (local.set $i (i32.const 0))
        (block $copyLengthsDone
          (loop $copyLengths
            (br_if $copyLengthsDone (i32.ge_u (local.get $i) (local.get $monthCount)))
            (i32.store
              (i32.add (global.get $s_WS_LENGTHS) (i32.mul (local.get $i) (i32.const 4)))
              (i32.load (i32.add (global.get $s_LENGTHS) (i32.mul (local.get $i) (i32.const 4)))))
            (local.set $i (i32.add (local.get $i) (i32.const 1)))
            (br $copyLengths)))
        (i32.store offset=112 (global.get $ctx) (local.get $G))
        (i32.store offset=116 (global.get $ctx) (local.get $L))
        (i32.store offset=120 (global.get $ctx) (local.get $required))
        (i32.store offset=124 (global.get $ctx) (local.get $cutletCount))
        (i32.store offset=128 (global.get $ctx) (local.get $monthCount))
        (if (local.get $fase) (then (return (i32.const 0))))
    ))
    (if (i32.or (i32.eqz (local.get $fase)) (i32.eq (local.get $fase) (i32.const 60))) (then
        ;; Tejido completo: conteo empaquetado exacto y reconstrucción lexicográfica por rango, sello 32.
        (call $s_wp_build (global.get $s_N))
        (call $weaveBySeal32)

        ;; Nombres distintos de meses, sello 33 en la vasija 5.
        (call $s_fi_falling_factorial (i32.const 47) (local.get $monthCount) (global.get $s_N))
        (call $s_select_family (i32.const 5) (i32.const 33) (global.get $s_N) (global.get $s_FI_RANK))
        (drop (call $namesAfterComparison (i32.const 47) (local.get $monthCount) (global.get $s_FI_RANK) (global.get $s_FI_MONTH_NAMES)))

        (call $validarNombres (global.get $s_FI_MONTH_NAMES) (local.get $monthCount) (i32.const 47))
        (i32.store offset=112 (global.get $ctx) (local.get $G))
        (i32.store offset=116 (global.get $ctx) (local.get $L))
        (i32.store offset=120 (global.get $ctx) (local.get $required))
        (i32.store offset=124 (global.get $ctx) (local.get $cutletCount))
        (i32.store offset=128 (global.get $ctx) (local.get $monthCount))
        (if (local.get $fase) (then (return (i32.const 0))))
    ))
    (if (i32.or (i32.eqz (local.get $fase)) (i32.eq (local.get $fase) (i32.const 70))) (then
        (i32.store (global.get $s_STRUCTURE) (local.get $cutletCount))
        (i32.store offset=4 (global.get $s_STRUCTURE) (global.get $s_FI_PARTITION))
        (i32.store offset=8 (global.get $s_STRUCTURE) (global.get $s_FI_CUTLET_NAMES))
        (i32.store offset=12 (global.get $s_STRUCTURE) (local.get $monthCount))
        (i32.store offset=16 (global.get $s_STRUCTURE) (global.get $s_LENGTHS))
        (i32.store offset=20 (global.get $s_STRUCTURE) (global.get $s_WF_OUT))
        (i32.store offset=24 (global.get $s_STRUCTURE) (global.get $s_FI_MONTH_NAMES))
        (i32.store offset=28 (global.get $s_STRUCTURE) (local.get $G))
        (i32.store offset=32 (global.get $s_STRUCTURE) (local.get $L))
        (i32.store offset=36 (global.get $s_STRUCTURE) (local.get $required))
    ))
    (global.get $s_STRUCTURE))

  ;; La clave histórica de la única estructura residente es el número de año.
  (global $legacyCacheNumber (mut i32) (i32.const 0))
  (global $legacyCacheValue (mut i32) (i32.const 0))
  (func $oldCacheGet (param $year i32) (result i32)
    (if (i32.eqz (global.get $legacyCacheValue)) (then (return (i32.const 0))))
    (if (call $w_cmp (global.get $legacyCacheNumber) (call $year_number (local.get $year)))
      (then (return (i32.const 0))))
    (global.get $legacyCacheValue))
  (func $oldCacheSet (param $year i32) (param $value i32)
    (global.set $legacyCacheNumber (call $w_copy (call $year_number (local.get $year))))
    (global.set $legacyCacheValue (local.get $value)))

  ;; PATCH19. La estructura y sus vectores tienen una sola residencia.
  ;; La clave numérica heredada no identifica el cálculo ni las dos puertas.
  (global $cacheCalculationDay (mut i32) (i32.const 0))
  (global $cacheOpenDay (mut i32) (i32.const 0))
  (global $cacheCloseDay (mut i32) (i32.const 0))
  (func $cacheGetWithActionGuard (param $year i32) (param $c i32) (result i32)
    (local $value i32)
    (local.set $value (call $oldCacheGet (local.get $year)))
    (if (i32.eqz (local.get $value)) (then (return (i32.const 0))))
    (if (call $w_cmp (global.get $cacheCalculationDay) (local.get $c)) (then (return (i32.const 0))))
    (if (call $w_cmp (global.get $cacheOpenDay) (call $year_open_day (local.get $year))) (then (return (i32.const 0))))
    (if (call $w_cmp (global.get $cacheCloseDay) (call $year_close_day (local.get $year))) (then (return (i32.const 0))))
    (local.get $value))

  (func $cachePutWithGuard (param $year i32) (param $c i32) (param $value i32)
    (local $day i32) (local $open i32) (local $close i32)
    (if (i32.eqz (local.get $value)) (then unreachable))
    (local.set $day (call $w_copy (local.get $c)))
    (local.set $open (call $w_copy (call $year_open_day (local.get $year))))
    (local.set $close (call $w_copy (call $year_close_day (local.get $year))))
    (global.set $legacyCacheValue (i32.const 0))
    (global.set $cacheCalculationDay (local.get $day))
    (global.set $cacheOpenDay (local.get $open))
    (global.set $cacheCloseDay (local.get $close))
    (call $oldCacheSet (local.get $year) (local.get $value)))

  (func $cachedYearStructure (param $cDay i32) (param $year i32) (param $originalTargetDay i32) (result i32)
    (local $entry i32)
    (local.set $entry (call $cacheGetWithActionGuard (local.get $year) (local.get $cDay)))
    (if (local.get $entry) (then (return (local.get $entry))))
    ;; Invalidar antes de tocar los vectores compartidos y publicar solo tras validar.
    (global.set $legacyCacheValue (i32.const 0))
    (local.set $entry (call $build_year_structure_wide (local.get $cDay) (local.get $year) (local.get $originalTargetDay)))
    (if (i32.eqz (call $s_validate_structure (local.get $entry))) (then unreachable))
    (call $cachePutWithGuard (local.get $year) (local.get $cDay) (local.get $entry))
    (local.get $entry))

  ;; PATCH25. Ejecutar la estimación contigua histórica, aunque no sea la respuesta del mes.
  (func $oldContiguousMonthDayGuess (param $t i32) (param $first i32) (result i32)
    (if (i32.lt_s (call $w_cmp (local.get $t) (local.get $first)) (i32.const 0)) (then unreachable))
    (i32.add (call $w_diff_small_owned (local.get $t) (local.get $first)) (i32.const 1)))

  (func $resolve_year_structure_wide
    (param $cDay i32) (param $tDay i32) (param $year i32) (result i32)
    (local $structure i32) (local $cutletCount i32) (local $k i32) (local $part i32)
    (local $gateCursor i32) (local $startOffset i32) (local $endOffset i32)
    (local $cutletName i32) (local $dayInCutlet i32)
    (local $offsetFromOpen i32) (local $offset0 i32) (local $monthId i32)
    (local $monthName i32) (local $dayInMonth i32) (local $p i32)
    (local $legacyMark i32) (local $yearFirstDay i32)

    (if (i32.eqz (call $year_interval_contains (local.get $year) (local.get $tDay))) (then unreachable))
    (local.set $structure (call $cachedYearStructure (local.get $cDay) (local.get $year) (local.get $tDay)))
    (local.set $cutletCount (i32.load (local.get $structure)))
    (local.set $offsetFromOpen (call $w_diff_small_owned (local.get $tDay) (call $year_open_day (local.get $year))))
    (if (i32.eqz (local.get $offsetFromOpen)) (then unreachable))

    ;; La partición está expresada en huecos de puerta. Los desplazamientos materializados durante
    ;; build_year_structure permiten resolver la chuleta sin recalcular salsa ni puertas.
    (local.set $k (i32.const 0))
    (local.set $gateCursor (i32.const 0))
    (block $cutletFound
      (loop $cutlets
        (br_if $cutletFound (i32.ge_u (local.get $k) (local.get $cutletCount)))
        (local.set $startOffset
          (i32.load (i32.add (global.get $s_GATE_OFFSETS) (i32.mul (local.get $gateCursor) (i32.const 4)))))
        (local.set $part
          (i32.load (i32.add (global.get $s_FI_PARTITION) (i32.mul (local.get $k) (i32.const 4)))))
        (local.set $gateCursor (i32.add (local.get $gateCursor) (local.get $part)))
        (local.set $endOffset
          (i32.load (i32.add (global.get $s_GATE_OFFSETS) (i32.mul (local.get $gateCursor) (i32.const 4)))))
        (if (i32.and
              (i32.gt_u (local.get $offsetFromOpen) (local.get $startOffset))
              (i32.le_u (local.get $offsetFromOpen) (local.get $endOffset)))
          (then
            (local.set $cutletName
              (i32.load (i32.add (global.get $s_FI_CUTLET_NAMES) (i32.mul (local.get $k) (i32.const 4)))))
            (local.set $dayInCutlet (i32.sub (local.get $offsetFromOpen) (local.get $startOffset)))
            (br $cutletFound)))
        (local.set $k (i32.add (local.get $k) (i32.const 1)))
        (br $cutlets)))
    (if (i32.ge_u (local.get $k) (local.get $cutletCount)) (then unreachable))

    (local.set $offset0 (i32.sub (local.get $offsetFromOpen) (i32.const 1)))
    (local.set $monthId (i32.load (i32.add (global.get $s_WF_OUT) (i32.mul (local.get $offset0) (i32.const 4)))))
    (if (i32.or (i32.eqz (local.get $monthId)) (i32.gt_u (local.get $monthId) (global.get $s_MONTH_COUNT))) (then unreachable))
    (local.set $monthName (i32.load (i32.add (global.get $s_FI_MONTH_NAMES) (i32.mul (i32.sub (local.get $monthId) (i32.const 1)) (i32.const 4)))))
    ;; El cálculo antiguo se ejecuta realmente; luego se pisa su resultado.
    (local.set $legacyMark (global.get $W_HEAP))
    (local.set $yearFirstDay (call $w_copy (call $year_open_day (local.get $year))))
    (call $w_add_small_signed_inplace (local.get $yearFirstDay) (i32.const 1))
    (local.set $dayInMonth (call $oldContiguousMonthDayGuess (local.get $tDay) (local.get $yearFirstDay)))
    (i32.store offset=80 (global.get $ctx) (local.get $dayInMonth))
    (global.set $W_HEAP (local.get $legacyMark))
    (local.set $p (i32.const 0))
    (local.set $dayInMonth (i32.const 0))
    (block $monthCountDone
      (loop $monthCountLoop
        (br_if $monthCountDone (i32.gt_u (local.get $p) (local.get $offset0)))
        (if (i32.eq
              (i32.load (i32.add (global.get $s_WF_OUT) (i32.mul (local.get $p) (i32.const 4))))
              (local.get $monthId))
          (then (local.set $dayInMonth (i32.add (local.get $dayInMonth) (i32.const 1)))))
        (local.set $p (i32.add (local.get $p) (i32.const 1)))
        (br $monthCountLoop)))

    (i32.store (global.get $s_RESULT_RECORD) (call $year_number (local.get $year)))
    (i32.store offset=4 (global.get $s_RESULT_RECORD) (local.get $cutletName))
    (i32.store offset=8 (global.get $s_RESULT_RECORD) (local.get $dayInCutlet))
    (i32.store offset=12 (global.get $s_RESULT_RECORD) (local.get $monthName))
    (i32.store offset=16 (global.get $s_RESULT_RECORD) (local.get $dayInMonth))
    (global.get $s_RESULT_RECORD))

  ;; Los identificadores de los nombres siguen el índice canónico. Una máscara
  ;; de 64 bits cubre los dos catálogos sin consultar cadenas ni orden local.
  (func $validarNombres (param $base i32) (param $n i32) (param $max i32)
    (local $id i32) (local $vistos i64) (local $bit i64)
    (if (i32.ge_u (i32.sub (local.get $n) (i32.const 1)) (local.get $max)) (then unreachable))
    (loop $siguiente
      (local.set $id (i32.load (local.get $base)))
      (if (i32.ge_u (i32.sub (local.get $id) (i32.const 1)) (local.get $max)) (then unreachable))
      (local.set $bit (i64.shl (i64.const 1) (i64.extend_i32_u (local.get $id))))
      (if (i64.ne (i64.and (local.get $vistos) (local.get $bit)) (i64.const 0)) (then unreachable))
      (local.set $vistos (i64.or (local.get $vistos) (local.get $bit)))
      (local.set $base (i32.add (local.get $base) (i32.const 4)))
      (local.set $n (i32.sub (local.get $n) (i32.const 1)))
      (br_if $siguiente (local.get $n))))
  (func $comprobarParticion (param $n i32) (param $g i32) (param $exigida i32)
    (local $i i32) (local $k i32) (local $suma i32) (local $encontrada i32)
    (if (i32.gt_u (i32.sub (local.get $n) (i32.const 6)) (i32.const 11)) (then unreachable))
    (loop $partes
      (local.set $k (i32.load (i32.add (global.get $s_FI_PARTITION) (i32.shl (local.get $i) (i32.const 2)))))
      (if (i32.ge_u (i32.sub (local.get $k) (i32.const 1)) (local.get $g)) (then unreachable))
      (local.set $suma (i32.add (local.get $suma) (local.get $k)))
      (if (i32.eq (local.get $suma) (local.get $exigida)) (then (local.set $encontrada (i32.const 1))))
      (local.set $i (i32.add (local.get $i) (i32.const 1)))
      (br_if $partes (i32.lt_u (local.get $i) (local.get $n))))
    (if (i32.ne (local.get $suma) (local.get $g)) (then unreachable))
    (if (i32.and (i32.ne (local.get $exigida) (i32.const -1)) (i32.eqz (local.get $encontrada))) (then unreachable)))

  ;; El registro de fases contiene día de cálculo, objetivo, año, puntero
  ;; provisional, resultado, modo, banderas e indicadores de ambos gestores.
  ;; Cada reserva precede a las escrituras. Los fallos de invariantes son finales.
  (func $calendarDateSpaghetti (param $cDay i32) (param $tDay i32) (result i32)
    (local $pc i32) (local $year i32) (local $entrada i32) (local $r i32)
    (local $saldo i32) (local $marca i32)
    (local.set $saldo (i32.const 3))
    (memory.fill (global.get $ctx) (i32.const 0) (i32.const 6096))
    (i32.store (global.get $ctx) (local.get $cDay))
    (i32.store offset=4 (global.get $ctx) (local.get $tDay))
    (i32.store offset=24 (global.get $ctx) (i32.const 1))
    (i32.store offset=28 (global.get $ctx) (i32.const 4095))
    (loop $despacharCalendario
      (i32.store offset=8 (global.get $ctx) (local.get $pc))
      (call $registrar (local.get $pc))
      (local.set $marca (global.get $W_HEAP))
      (if (i32.eqz (call $reservarPaso (i32.const 0) (local.get $pc))) (then
        (if (i32.eqz (local.get $saldo)) (then unreachable))
        (local.set $saldo (i32.sub (local.get $saldo) (i32.const 1)))
        (call $recuperarPaso (i32.const 0) (local.get $pc) (local.get $marca))
        (br $despacharCalendario)))
      (if (i32.eqz (local.get $pc)) (then
        (if (i32.or (i32.gt_u (call $w_len (local.get $cDay)) (i32.const 3))
                    (i32.gt_u (call $w_len (local.get $tDay)) (i32.const 3))) (then unreachable))
        (local.set $pc (i32.const 10)) (i32.store (i32.const 34096) (i32.const 0)) (br $despacharCalendario)))
      (if (i32.eq (local.get $pc) (i32.const 10)) (then
        (local.set $year (call $find_target_year_wide (local.get $cDay) (local.get $tDay)))
        (if (i32.eqz (call $year_interval_contains (local.get $year) (local.get $tDay))) (then unreachable))
        (i32.store offset=12 (global.get $ctx) (local.get $year))
        (local.set $pc (i32.const 20)) (i32.store (i32.const 34096) (i32.const 0)) (br $despacharCalendario)))
      (if (i32.eq (local.get $pc) (i32.const 20)) (then
        (local.set $entrada (call $cacheGetWithActionGuard (local.get $year) (local.get $cDay)))
        (if (local.get $entrada) (then
          (local.set $pc (i32.const 80)) (i32.store (i32.const 34096) (i32.const 0)) (br $despacharCalendario)))
        (global.set $legacyCacheValue (i32.const 0))
        (local.set $pc (i32.const 30)) (i32.store (i32.const 34096) (i32.const 0)) (br $despacharCalendario)))
      (if (i32.and (i32.ge_u (local.get $pc) (i32.const 30)) (i32.le_u (local.get $pc) (i32.const 70))) (then
        ;; Reentrada del mismo constructor histórico, con estado por instancia.
        (global.set $faseArmado (local.get $pc))
        (local.set $entrada (call $build_year_structure_wide (local.get $cDay) (local.get $year) (local.get $tDay)))
        (global.set $faseArmado (i32.const 0))
        (if (i32.eq (local.get $pc) (i32.const 70)) (then
          (i32.store offset=16 (global.get $ctx) (local.get $entrada))
          (if (i32.ne (local.get $entrada) (global.get $s_STRUCTURE)) (then unreachable))
          (if (i32.eqz (call $s_validate_structure (local.get $entrada))) (then unreachable))
          (i32.store offset=16 (global.get $ctx) (i32.const 0))
          (call $cachePutWithGuard (local.get $year) (local.get $cDay) (local.get $entrada)))
          (else (if (local.get $entrada) (then unreachable))))
        (local.set $pc (i32.add (local.get $pc) (i32.const 10))) (i32.store (i32.const 34096) (i32.const 0)) (br $despacharCalendario)))
      (if (i32.eq (local.get $pc) (i32.const 80)) (then
        (if (i32.ne (call $cacheGetWithActionGuard (local.get $year) (local.get $cDay)) (global.get $s_STRUCTURE)) (then unreachable))
        (call $metrica (i32.const 34048))
        (local.set $r (call $resolve_year_structure_wide (local.get $cDay) (local.get $tDay) (local.get $year)))
        (if (i32.ne (local.get $r) (global.get $s_RESULT_RECORD)) (then unreachable))
        (if (call $w_cmp (i32.load (local.get $r)) (call $year_number (local.get $year))) (then unreachable))
        (if (i32.ge_u (i32.sub (i32.load offset=4 (local.get $r)) (i32.const 1)) (i32.const 17)) (then unreachable))
        (if (i32.ge_u (i32.sub (i32.load offset=8 (local.get $r)) (i32.const 1)) (i32.const 5778)) (then unreachable))
        (if (i32.ge_u (i32.sub (i32.load offset=12 (local.get $r)) (i32.const 1)) (i32.const 47)) (then unreachable))
        (if (i32.ge_u (i32.sub (i32.load offset=16 (local.get $r)) (i32.const 1)) (i32.const 123)) (then unreachable))
        (local.set $pc (i32.const 90)) (i32.store (i32.const 34096) (i32.const 0)) (br $despacharCalendario)))
      (if (i32.ne (local.get $pc) (i32.const 90)) (then unreachable))
      (i32.store offset=20 (global.get $ctx) (local.get $r))
      (call $metrica (i32.const 34052))
      (i32.store (i32.const 34096) (i32.const 0))
      (return (local.get $r)))
    unreachable)
  (func $calendar_date_wide (param $cDay i32) (param $tDay i32) (result i32)
    (call $calendarDateSpaghetti (local.get $cDay) (local.get $tDay)))

  (func $s_validate_structure (param $structure i32) (result i32)
    (local $m i32) (local $L i32) (local $i i32) (local $p i32)
    (local $sum i32) (local $id i32) (local $count i32)
    (local $first i32) (local $last i32) (local $prevFirst i32) (local $prevLast i32)
    (local.set $m (i32.load offset=12 (local.get $structure)))
    (local.set $L (i32.load offset=32 (local.get $structure)))
    (local.set $i (i32.const 0))
    (local.set $sum (i32.const 0))
    (block $lengthsDone
      (loop $lengths
        (br_if $lengthsDone (i32.ge_u (local.get $i) (local.get $m)))
        (local.set $count (i32.load (i32.add (global.get $s_LENGTHS) (i32.mul (local.get $i) (i32.const 4)))))
        (if (i32.or (i32.lt_u (local.get $count) (i32.const 4)) (i32.gt_u (local.get $count) (i32.const 123))) (then (return (i32.const 0))))
        (local.set $sum (i32.add (local.get $sum) (local.get $count)))
        (local.set $i (i32.add (local.get $i) (i32.const 1)))
        (br $lengths)))
    (if (i32.ne (local.get $sum) (local.get $L)) (then (return (i32.const 0))))

    (local.set $prevFirst (i32.const -1))
    (local.set $prevLast (i32.const -1))
    (local.set $id (i32.const 1))
    (block $monthsDone
      (loop $months
        (br_if $monthsDone (i32.gt_u (local.get $id) (local.get $m)))
        (local.set $count (i32.const 0))
        (local.set $first (i32.const -1))
        (local.set $last (i32.const -1))
        (local.set $p (i32.const 0))
        (block $scanDone
          (loop $scan
            (br_if $scanDone (i32.ge_u (local.get $p) (local.get $L)))
            (if (i32.eq (i32.load (i32.add (global.get $s_WF_OUT) (i32.mul (local.get $p) (i32.const 4)))) (local.get $id))
              (then
                (if (i32.eq (local.get $first) (i32.const -1)) (then (local.set $first (local.get $p))))
                (local.set $last (local.get $p))
                (local.set $count (i32.add (local.get $count) (i32.const 1)))))
            (local.set $p (i32.add (local.get $p) (i32.const 1)))
            (br $scan)))
        (if (i32.ne (local.get $count) (i32.load (i32.add (global.get $s_LENGTHS) (i32.mul (i32.sub (local.get $id) (i32.const 1)) (i32.const 4))))) (then (return (i32.const 0))))
        (if (i32.or (i32.le_s (local.get $first) (local.get $prevFirst)) (i32.le_s (local.get $last) (local.get $prevLast))) (then (return (i32.const 0))))
        (local.set $prevFirst (local.get $first))
        (local.set $prevLast (local.get $last))
        (local.set $id (i32.add (local.get $id) (i32.const 1)))
        (br $months)))
    (i32.const 1))
  ;; ABI inicial: una consulta por instancia. 0=sin consulta, 1=en curso/fallo, 2=resultado válido.
  ;; Una trampa invalida la instancia; el host debe descartarla.
  (global $production_state (mut i32) (i32.const 0))
  (func (export "calendar_status") (result i32) (global.get $production_state))
  (func (export "calendar_date") (param $c i64) (param $t i64) (result i32)
    (local $cp i32) (local $tp i32) (local $r i32)
    (if (i32.ne (global.get $production_state) (i32.const 0)) (then unreachable))
    (global.set $production_state (i32.const 1))
    (local.set $cp (call $w_from_i64 (local.get $c)))
    (local.set $tp (call $w_from_i64 (local.get $t)))
    (local.set $r (call $calendar_date_wide (local.get $cp) (local.get $tp)))
    (if (i32.ne (local.get $r) (global.get $s_RESULT_RECORD)) (then unreachable))
    (if (i32.eqz (call $s_validate_structure (global.get $s_STRUCTURE))) (then unreachable))
    (global.set $production_state (i32.const 2))
    (i32.const 1))
  (func $production_require_result
    (if (i32.ne (global.get $production_state) (i32.const 2)) (then unreachable)))
  (func (export "calendar_structure_ptr") (result i32)
    (call $production_require_result) (global.get $s_STRUCTURE))
  (func (export "wide_calendar_result_year") (result i32)
    (call $production_require_result) (i32.load offset=0 (global.get $s_RESULT_RECORD)))
  (func (export "wide_calendar_result_cutlet") (result i32)
    (call $production_require_result) (i32.load offset=4 (global.get $s_RESULT_RECORD)))
  (func (export "wide_calendar_result_day_in_cutlet") (result i32)
    (call $production_require_result) (i32.load offset=8 (global.get $s_RESULT_RECORD)))
  (func (export "wide_calendar_result_month") (result i32)
    (call $production_require_result) (i32.load offset=12 (global.get $s_RESULT_RECORD)))
  (func (export "wide_calendar_result_day_in_month") (result i32)
    (call $production_require_result) (i32.load offset=16 (global.get $s_RESULT_RECORD)))
)
