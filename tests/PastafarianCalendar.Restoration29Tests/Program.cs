using System.Numerics;
using PastafarianCalendar.Monster;
using PastafarianCalendar.Stage01Tests.Normative;

Console.SetOut(new StreamWriter(Console.OpenStandardOutput(),
    new System.Text.UTF8Encoding(false)) { AutoFlush = true });

var m = NormativeScroll.M;
var m2 = m * m;
var m3 = m2 * m;
var patch = new OriginalRankPatch14();
var historical = new WideDigitOrderPatchWrapper();
var manager = new MonsterManager();
var validator = new MonsterValidationManager();
var dispatcher = new MonsterDispatcher(validator, new MonsterMetricsManager());
int shortCases = 0, wideCases = 0, production = 0, sequential = 0;
int forward = 0, backward = 0, guards = 0, failures = 0, oldWide = 0;
int redShort = 0, redWide = 0, redProduction = 0;

void Require(bool ok, string label)
{
    if (!ok) { failures++; Console.WriteLine("إخفاق غير متوقع: " + label); }
}
void Reject(Action action, string label)
{
    try { action(); Require(false, "لم يرفض " + label); }
    catch (MonsterValidationException) { guards++; }
}

// حساب مستقل من الخانة العليا بهورنر. لا نمرّر ناتج الإنتاج لتوليد التوقع.
(BigInteger Initial, int Places, BigInteger Space) Pack(AnswerStream s, BigInteger n)
{
    var places = 1;
    while (BigInteger.Pow(m, places) < n) places++;
    var value = BigInteger.Zero;
    for (int j = places - 1; j >= 0; j--)
        value = value * m + (NormativeScroll.AnswerAt(s, j) - 1);
    return (value + 1, places, BigInteger.Pow(m, places));
}

void Compare(AnswerStream s, BigInteger n, OriginalRankPatch14Result got, int? day = null)
{
    var (x, places, space) = Pack(s, n);
    var limit = space - space % n;
    var accepted = x <= limit ? x : s.DirectionStep == 1 ? BigInteger.One : limit;
    var count = ((accepted - x) * s.DirectionStep + space) % space;
    var expected = accepted % n;
    if (expected.IsZero) expected = n;
    Require(got.IsWide == (n > m) && got.Places == places && got.Space == space &&
        got.Initial == x && got.Accepted == accepted && got.RejectedCount == count &&
        got.Rank == expected && got.Rank >= 1 && got.Rank <= n, "شهادة أول قبول");
    if (count <= 65537)
    {
        Require(NormativeScroll.ChooseRank(s, n) == expected, "المرجع التتابعي");
        sequential++;
    }
    if (n > m)
    {
        Require(historical.Patch(new LegacyBowlQuestionResult(s.First, s.DirectionStep), n)
            == expected, "ضابط الرقعة التاريخية الواسعة");
        oldWide++;
        if (count > 0) { if (s.DirectionStep > 0) forward++; else backward++; }
    }
    Console.WriteLine($"حالة {day?.ToString() ?? "-"} {s.First} {s.DirectionStep} {n} {got.Places} {got.Space} {got.Initial} {got.RejectedCount} {got.Accepted} {got.Rank}");
}

void Check(AnswerStream s, BigInteger n)
{
    var stream = new LegacyBowlQuestionResult(s.First, s.DirectionStep);
    var result = patch.Patch(stream, n);
    validator.ValidateOriginalRankPatch14(new MonsterContext(0, 0) { OriginalRank14FamilySize = n },
        stream, result);
    Compare(s, n, result);
    if (n <= m) shortCases++; else wideCases++;
}

foreach (var direction in new[] { -1, 1 })
foreach (var first in new[] { BigInteger.One, new BigInteger(2), m / 3, m / 2, m / 2 + 1, m - 2, m - 1, m })
{
    var s = new AnswerStream(first, direction);
    foreach (var n in new[] { BigInteger.One, new BigInteger(5), m / 2 + 1, m - 1, m,
        m + 1, m + 2, m2 / 2 + 1, m2 - 1, m2, m2 + 1, m3 / 2 + 1, m3 - 1, m3,
        m3 + 1, BigInteger.Pow(m, 7) + 1 })
    {
        Check(s, n);
        if (first == 1 || first == m - 1 || first == m)
        {
            if (n == 1 || n == m) redShort++;
            if (n == m + 1 || n == m2 || n == m3) redWide++;
        }
    }
}

// نضع الحد قبل العدد وعنده وبعده. تشمل الحالات التفافاً أمامياً ورفضاً خلفياً.
foreach (var s in new[] { new AnswerStream(m - 1, 1), new AnswerStream(1, -1) })
{
    var (x, _, _) = Pack(s, m2);
    Require(x - 1 > m2 / 2 && x + 1 <= m2, "تثبيت حد الخانتين");
    foreach (var n in new[] { x - 1, x, x + 1 }) Check(s, n);
}

// جانبا حد السير الحرفي. يتطلب المرجع خطوة إضافية في الحالة الثانية.
foreach (int distance in new[] { 65536, 65537 })
    Check(new AnswerStream(1, -1), m2 - m + 1 - distance);

foreach (int day in new[] { -1, 1 })
{
    var s = NormativeScroll.AskBowl(NormativeScroll.Sauce(0, day), 2, 21);
    foreach (var n in new[] { BigInteger.One, m, m + 1, m2 / 2 + 1, m2, m2 + 1, m3 })
    {
        var ctx = manager.ExecuteOriginalRankPatch14(0, day, 2, 21, n);
        var result = ctx.OriginalRankPatch14Result ?? throw new Exception("غابت نتيجة المدير.");
        Require(ctx.Status == "ORIGINAL_RANK_PATCH14_COMPLETE" && ctx.Phase == ctx.Status &&
            ctx.OriginalRank14FamilySize == n && ctx.PatchedBowlQuestionResult?.First == s.First &&
            ctx.PatchedBowlQuestionResult?.DirectionStep == s.DirectionStep &&
            ctx.BranchTrace.Last() == (n > m ? "ORIGINAL_RANK_PATCH14_WIDE" : "ORIGINAL_RANK_PATCH14_SHORT") &&
            ctx.Metrics.GetValueOrDefault("original.rank14.patch.dispatch") == 1 &&
            ctx.Metrics.GetValueOrDefault("patched.sealed.bowl.question.dispatch") == 1 &&
            ctx.OriginalRankPatch13Result is null && ctx.OriginalBiasedRank13FamilySize is null &&
            ctx.OriginalBiasedRank13Result is null && ctx.PatchedShortFamilyRankResult is null &&
            ctx.PatchedWideRankResult is null, "استقلال السياق ومسار السؤال");
        Compare(s, n, result, day);
        Require(CalendarDateSpaghetti.EvaluateOriginalRankPatch14(0, day, 2, 21, n) == result.Rank,
            "المدخل العام");
        if (n == m + 1 || n == m2) redProduction++;
        production++;
        int before = ctx.BranchTrace.Count;
        Reject(() => dispatcher.DispatchOriginalRankPatch14(ctx), "تكرار التثبيت");
        Require(ctx.BranchTrace.Count == before && ctx.OriginalRankPatch14Result == result &&
            ctx.Metrics["original.rank14.patch.dispatch"] == 1, "ثبات النتيجة عند التكرار");
    }
}

var valid = new LegacyBowlQuestionResult(m - 1, 1);
foreach (var n in new[] { -BigInteger.One, BigInteger.Zero })
{
    Reject(() => patch.Patch(valid, n), "حجم غير موجب");
    Reject(() => manager.ExecuteOriginalRankPatch14(0, 0, 1, 21, n), "حجم المدير");
    Reject(() => CalendarDateSpaghetti.EvaluateOriginalRankPatch14(0, 0, 1, 21, n), "حجم المدخل العام");
}
Reject(() => patch.Patch(null!, m + 1), "غياب التيار");
foreach (var x in new[] { BigInteger.Zero, m + 1 })
    Reject(() => patch.Patch(new LegacyBowlQuestionResult(x, 1), m2), "أول جواب");
foreach (int step in new[] { -2, 0, 2 })
    Reject(() => patch.Patch(new LegacyBowlQuestionResult(1, step), m + 1), "اتجاه التيار");
foreach (int id in new[] { 0, 7 })
    Reject(() => manager.ExecuteOriginalRankPatch14(0, 0, id, 31, m2), "معرّف الوعاء");
Reject(() => manager.ExecuteOriginalRankPatch14(0, 0, 2, 22, m2), "الحاتم");

var dirty = manager.Prepare(0, 1);
dirty.LegacyQueriedBowlId = 2;
dirty.LegacyBowlQuestionSeal = 21;
dirty.OriginalRank14FamilySize = m2;
dirty.OriginalBiasedRank13FamilySize = 1;
int trace = dirty.BranchTrace.Count;
Reject(() => dispatcher.DispatchOriginalRankPatch14(dirty), "اختلاط المسارين");
Require(dirty.Status == "BOOTSTRAP_READY" && dirty.BranchTrace.Count == trace &&
    dirty.PatchedBowlQuestionResult is null && dirty.OriginalRankPatch14Result is null,
    "عدم التثبيت الجزئي");

var witness = patch.Patch(valid, m2 - 2);
var clean = new MonsterContext(0, 0) { OriginalRank14FamilySize = m2 - 2 };
foreach (var bad in new[] { witness with { Places = 3 }, witness with { Space = m2 + 1 },
    witness with { Initial = witness.Initial - 1 }, witness with { Accepted = 2 },
    witness with { RejectedCount = witness.RejectedCount - 1 }, witness with { Rank = 2 } })
    Reject(() => validator.ValidateOriginalRankPatch14(clean, valid, bad), "شاهد محرّف");
Require(clean.OriginalRankPatch14Result is null, "بقاء سياق الفحص خالياً");

Require(redShort == 12 && redWide == 18 && redProduction == 4, "جميع حالات الاكتشاف السابق");
Require(shortCases == 80 && wideCases == 184 && production == 14 && oldWide == 194 &&
    sequential == 259 && forward == 9 && backward == 13 && guards == 36, "اكتمال الفئات");
Console.WriteLine($"الرقعة الأصلية 14: قصير={shortCases} واسع={wideCases} إنتاج={production} تتابعي={sequential} ضابط={oldWide} أمامي={forward} خلفي={backward} حراس={guards} إخفاقات={failures}");
return failures == 0 ? 0 : 2;
