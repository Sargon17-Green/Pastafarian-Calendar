module pastafari

// Bounded Native smoke of the promoted public five-field entrypoint.
// The separate Stage31 oracle gate is the independent numerical evidence.
fn test_patch15_numeric_date_foundation_native() {
	day := big_from_i64(-15_055_671)
	result := calendar_date_spaghetti(day, day) or { panic(err.msg()) }
	assert big_cmp(result.year_number, big_from_int(5000)) == 0
	assert result.cutlet_name == (cutlet_name_by_index(10) or { panic(err.msg()) })
	assert big_cmp(result.day_in_cutlet, big_from_int(503)) == 0
	assert result.month_name == (month_name_by_index(20) or { panic(err.msg()) })
	assert big_cmp(result.day_in_month, big_from_int(56)) == 0
	assert discovery15_output_shape_oracle(result)
	println('V_AMHARIC_PUBLIC_FOUNDATION_NATIVE_PASS FIELDS=5 CASES=1')
}

fn test_post55_big_mul_small_canonical_carry() {
	result := big_mul_small(big_from_int(999_999_999), u32(2_000_000_000))
	assert result.sign == 1
	assert result.limbs == [u32(0), 999_999_998, 1]
	assert result.str() == '1999999998000000000'
	assert big_eq(result, big_from_u64(u64(1_999_999_998_000_000_000)))
}

fn test_post55_big_mul_small_full_u32_range() {
	values := [u64(0), 1, 999_999_998, 999_999_999, 1_000_000_000, 4_294_967_295]
	factors := [u32(0), 1, 999_999_999, 1_000_000_000, 2_000_000_000, 4_294_967_295]
	for value in values {
		for factor in factors {
			expected := big_from_u64(value * u64(factor))
			actual := big_mul_small(big_from_u64(value), factor)
			assert actual.sign == expected.sign
			assert actual.limbs == expected.limbs
			assert actual.str() == expected.str()
			negative := big_mul_small(big_neg(big_from_u64(value)), factor)
			assert negative.sign == -expected.sign
			assert negative.limbs == expected.limbs
		}
	}
}

fn test_post55_big_mul_small_multiple_limbs() {
	result := big_mul_small(big_from_u64(u64(999_999_999_999_999_999)), u32(4_294_967_295))
	assert result.str() == '4294967294999999995705032705'
	assert result.limbs == [u32(705032705), u32(999999995), u32(294967294), u32(4)]
}
