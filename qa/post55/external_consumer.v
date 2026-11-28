module main

import pastafari

fn main() {
	day := pastafari.big_from_i64(-15_055_671)
	result := pastafari.calendar_date_spaghetti(day, day) or { panic(err.msg()) }
	assert result.year_number.str() == '5000'
	assert result.cutlet_name == 'ጊንጥ'
	assert result.day_in_cutlet.str() == '503'
	assert result.month_name == 'የውሃ ጉድጓድ'
	assert result.day_in_month.str() == '56'
	println('POST55_EXTERNAL_IMPORT_PASS FIELDS=5 CASES=1')
}
