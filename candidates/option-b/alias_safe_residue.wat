(module
  ;; Candidato aislado: una celda de residuo canónico y una operación de suma acotada.
  ;; No importa módulos, no asigna memoria y no usa scratch global.
  (memory (export "memory") 1 1)

  ;; Celda de 24 bytes: longitud u32 + cinco limbs little-endian base 2^30.
  (func $cell_pointer_is_valid (param $p i32) (result i32)
    (i32.and
      (i32.ne (local.get $p) (i32.const 0))
      (i32.and
        (i32.eqz (i32.and (local.get $p) (i32.const 3)))
        (i32.le_u (local.get $p) (i32.const 65512)))))

  (func $cells_overlap (param $dst i32) (param $src i32) (result i32)
    (i32.and
      (i32.lt_u (local.get $dst) (i32.add (local.get $src) (i32.const 24)))
      (i32.lt_u (local.get $src) (i32.add (local.get $dst) (i32.const 24)))))

  ;; 0=success, 1=bad pointer/partial overlap, 2=invalid source, 3=internal invariant.
  ;; delta is u32. Exact alias dst==src is supported; partial overlap is rejected.
  (func (export "residue_add_u32")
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

    ;; Add delta in base 2^30. All source limbs are loaded before any write.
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

    ;; M = [B-1, B-1, B-1, B-1, 127]. At most one subtraction is needed.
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

    ;; Commit only after every check and arithmetic step has succeeded.
    (i32.store (local.get $dst) (local.get $out_len))
    (i32.store offset=4 (local.get $dst) (local.get $v0))
    (i32.store offset=8 (local.get $dst) (local.get $v1))
    (i32.store offset=12 (local.get $dst) (local.get $v2))
    (i32.store offset=16 (local.get $dst) (local.get $v3))
    (i32.store offset=20 (local.get $dst) (local.get $v4))
    (i32.const 0))
)
