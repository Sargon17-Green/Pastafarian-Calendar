# التجميع هو نقطة الدخول الافتراضية. لا تستدعي الشفرة الناتجة أي أداة من أدوات البناء.
OUT ?= build/scroll
FALSE ?= false_int
.PHONY: all test
all:
	@bash tools/scroll/assemble.sh "$(OUT)"
test: all
	@bash qa/scroll/run.sh "$(OUT)" "$(FALSE)"
