module main

import os
import pastafari

fn catalog_index_for_numeric_projection(name string, kind pastafari.NameKind) int {
	for item in pastafari.source_language_catalog() {
		if item.kind == kind && item.text == name {
			return item.canonical_index
		}
	}
	panic('candidate output name is absent from the candidate catalog')
}

fn main() {
	if os.args.len != 3 {
		panic('usage: candidate_numeric_consumer CALCULATION_DAY TARGET_DAY')
	}
	calculation_day := pastafari.big_from_i64(os.args[1].i64())
	target_day := pastafari.big_from_i64(os.args[2].i64())
	result := pastafari.calendar_date_spaghetti(calculation_day, target_day) or {
		panic(err.msg())
	}
	// Names are converted back to their candidate-side indices only so that
	// this run grades numeric algorithmic output. It does not approve or grade
	// the Amharic text itself; independent catalog approval remains separate.
	cutlet_index := catalog_index_for_numeric_projection(result.cutlet_name,
		pastafari.NameKind.cutlet)
	month_index := catalog_index_for_numeric_projection(result.month_name,
		pastafari.NameKind.month)
	println('POST55_CANDIDATE_RESULT=${result.year_number.str()},${cutlet_index},${result.day_in_cutlet.str()},${month_index},${result.day_in_month.str()}')
}
