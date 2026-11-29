(module
  (type (;0;) (func (param i32) (result i64)))
  (type (;1;) (func (param i32 i32) (result i64)))
  (type (;2;) (func (param i32) (result i32)))
  (type (;3;) (func (param i32 i32) (result i32)))
  (type (;4;) (func (param i32 i32 i32)))
  (type (;5;) (func (param i32 i32 i32 i32 i32) (result i32)))
  (func (;0;) (type 0) (param i32) (result i64)
    (local i64)
    local.get 0
    local.get 0
    i64.load
    i64.const -7046029254386353131
    i64.add
    i64.store
    local.get 0
    i64.load
    local.set 1
    local.get 1
    local.get 1
    i64.const 30
    i64.shr_u
    i64.xor
    i64.const -4658895280553007687
    i64.mul
    local.set 1
    local.get 1
    local.get 1
    i64.const 27
    i64.shr_u
    i64.xor
    i64.const -7723592293110705685
    i64.mul
    local.set 1
    local.get 1
    local.get 1
    i64.const 31
    i64.shr_u
    i64.xor)
  (func (;1;) (type 1) (param i32 i32) (result i64)
    (local i64 i32 i64)
    i64.const -3750763034362895579
    local.set 2
    i32.const 0
    local.set 3
    block  ;; label = @1
      loop  ;; label = @2
        local.get 3
        local.get 1
        i32.ge_u
        br_if 1 (;@1;)
        local.get 0
        local.get 3
        i32.add
        i32.load8_u
        i64.extend_i32_u
        local.set 4
        local.get 2
        local.get 4
        i64.xor
        i64.const 1099511628211
        i64.mul
        local.set 2
        local.get 3
        i32.const 1
        i32.add
        local.set 3
        br 0 (;@2;)
      end
    end
    local.get 2)
  (func (;2;) (type 1) (param i32 i32) (result i64)
    local.get 0
    local.get 1
    call 1)
  (func (;3;) (type 2) (param i32) (result i32)
    (local i32)
    local.get 0
    i32.const 0
    i32.lt_s
    if (result i32)  ;; label = @1
      i32.const 0
      local.get 0
      i32.sub
    else
      local.get 0
    end
    i32.const 1
    i32.and)
  (func (;4;) (type 3) (param i32 i32) (result i32)
    (local i32)
    local.get 1
    i32.const 0
    i32.lt_s
    if (result i32)  ;; label = @1
      i32.const 0
      local.get 1
      i32.sub
    else
      local.get 1
    end
    local.set 2
    local.get 2
    i32.const 2
    i32.ge_s
    local.get 0
    i32.const 4
    i32.ge_s
    i32.and
    local.get 0
    i32.const 24
    i32.le_s
    i32.and)
  (func (;5;) (type 3) (param i32 i32) (result i32)
    local.get 1
    i32.const 18
    i32.ne
    if  ;; label = @1
      i32.const 0
      return
    end
    local.get 0
    local.get 1
    call 1
    i64.const -9068882639282266825
    i64.eq)
  (func (;6;) (type 4) (param i32 i32 i32)
    (local i32 i32 i32 i64)
    i32.const 0
    local.set 3
    block  ;; label = @1
      loop  ;; label = @2
        local.get 3
        local.get 1
        i32.ge_u
        br_if 1 (;@1;)
        local.get 2
        local.get 3
        i32.const 4
        i32.mul
        i32.add
        local.get 3
        i32.store
        local.get 3
        i32.const 1
        i32.add
        local.set 3
        br 0 (;@2;)
      end
    end
    local.get 1
    i32.const 1
    i32.sub
    local.set 3
    block  ;; label = @1
      loop  ;; label = @2
        local.get 3
        i32.const 1
        i32.lt_s
        br_if 1 (;@1;)
        local.get 0
        call 0
        local.get 3
        i32.const 1
        i32.add
        i64.extend_i32_u
        i64.rem_u
        i32.wrap_i64
        local.set 4
        local.get 2
        local.get 3
        i32.const 4
        i32.mul
        i32.add
        i32.load
        local.set 5
        local.get 2
        local.get 3
        i32.const 4
        i32.mul
        i32.add
        local.get 2
        local.get 4
        i32.const 4
        i32.mul
        i32.add
        i32.load
        i32.store
        local.get 2
        local.get 4
        i32.const 4
        i32.mul
        i32.add
        local.get 5
        i32.store
        local.get 3
        i32.const 1
        i32.sub
        local.set 3
        br 0 (;@2;)
      end
    end)
  (func (;7;) (type 5) (param i32 i32 i32 i32 i32) (result i32)
    (local i64 i32 i32 i32)
    local.get 2
    local.get 3
    call 5
    i32.eqz
    if  ;; label = @1
      i32.const 0
      return
    end
    local.get 2
    local.get 3
    call 1
    local.set 5
    i32.const 1024
    local.set 6
    local.get 6
    local.get 5
    i64.store
    i32.const 0
    local.set 7
    block  ;; label = @1
      loop  ;; label = @2
        local.get 7
        local.get 1
        i32.ge_u
        br_if 1 (;@1;)
        local.get 6
        call 0
        i64.const 255
        i64.and
        i32.wrap_i64
        local.set 8
        local.get 4
        local.get 7
        i32.add
        local.get 0
        local.get 7
        i32.add
        i32.load8_u
        local.get 8
        i32.xor
        i32.store8
        local.get 7
        i32.const 1
        i32.add
        local.set 7
        br 0 (;@2;)
      end
    end
    i32.const 1)
  (memory (;0;) 16)
  (export "memory" (memory 0))
  (export "fnv1a64" (func 1))
  (export "derive_seed_dqt" (func 2))
  (export "read_lsb" (func 3))
  (export "is_candidate" (func 4))
  (export "verify_key" (func 5))
  (export "shuffle_indices" (func 6))
  (export "decrypt_payload" (func 7)))
