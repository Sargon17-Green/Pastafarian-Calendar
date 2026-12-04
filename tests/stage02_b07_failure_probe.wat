(module
  (memory (export "memory") 1 1)

  (func (export "load_i32") (param $ptr i32) (result i32)
    (i32.load (local.get $ptr))
  )

  (func (export "explicit_trap") (result i32)
    unreachable
  )

  (func (export "try_grow") (result i32)
    (memory.grow (i32.const 1))
  )

  (func (export "hang")
    (loop $forever
      (br $forever)
    )
  )
)
