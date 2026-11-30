module main

import os
import pastafari

fn main() {
	if os.args.len != 3 {
		panic('usage: candidate_numeric_consumer CALCULATION_DAY TARGET_DAY')
	}
	calculation_day := pastafari.big_from_i64(os.args[1].i64())
	target_day := pastafari.big_from_i64(os.args[2].i64())
	result := pastafari.calendar_date_spaghetti(calculation_day, target_day) or {
		panic(err.msg())
	}
	// Emit the actual five public fields. The independent docs parser rejects
	// catalog names containing '|', so this record is unambiguous and does not
	// reverse-map candidate names through the candidate catalog.
	println('POST55_CANDIDATE_RESULT=${result.year_number.str()}|${result.cutlet_name}|${result.day_in_cutlet.str()}|${result.month_name}|${result.day_in_month.str()}')
}
