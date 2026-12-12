using System.Numerics;
using PastafarianCalendar.Monster;
using PastafarianCalendar.Stage01Tests.Normative;

// تثبيت ترميز المخرج الموجّه دون الاعتماد على صفحة رموز وحدة التحكم.
Console.SetOut(new System.IO.StreamWriter(Console.OpenStandardOutput(), new System.Text.UTF8Encoding(false)) { AutoFlush = true });

// الاكتشاف الأصلي 14: المسار القصير المقبول لا يغطي الأسر الواسعة.
// هذا اختبار للفشل المقصود في المسار الفعلي السابق، لا تنفيذ للرقعة 14.
var m = NormativeScroll.M;
var previous = new OriginalRankPatch13();
var historicalWide = new WideDigitOrderPatchWrapper();
var manager = new MonsterManager();
int shortMatches = 0, wideRejections = 0, wideControls = 0;
int productionRejections = 0, productionControls = 0, unexpected = 0;

void Require(bool ok, string label)
{
    if (!ok) { unexpected++; Console.WriteLine("إخفاق غير متوقع: " + label); }
}

bool ExpectedRejection(Action action, string message, string label)
{
    try { action(); Require(false, label + ": لم يحدث الرفض المتوقع"); }
    catch (MonsterValidationException e)
    {
        if (e.Message == message) return true;
        Require(false, label + ": سبب رفض مختلف: " + e.Message);
    }
    return false;
}

foreach (int step in new[] { -1, 1 })
foreach (var first in new[] { BigInteger.One, m - 1, m })
{
    var stream = new LegacyBowlQuestionResult(first, step);
    var reference = new AnswerStream(first, step);
    foreach (var n in new[] { BigInteger.One, m })
    {
        var rank = previous.Patch(stream, n).Rank;
        Require(rank == NormativeScroll.ChooseRank(reference, n), "ضابط المسار القصير");
        shortMatches++;
    }
    // عند N=M+1 لا يزيد ذيل الرفض على خطوة واحدة؛ وعند القوى الكاملة لا يوجد ذيل.
    // لذا يبقى المرجع التتابعي محدوداً دون تغيير منطقه.
    foreach (var n in new[] { m + 1, m * m, m * m * m })
    {
        var expected = NormativeScroll.ChooseRank(reference, n);
        Require(expected >= 1 && expected <= n, "مجال الرتبة المرجعية");
        if (ExpectedRejection(() => { _ = previous.Patch(stream, n); },
            "تيار الرقعة الأصلية أو حجم العائلة غير صالح.", "المسار القصير مع أسرة واسعة"))
            wideRejections++;
        var control = historicalWide.Patch(stream, n);
        Require(control == expected, "ضابط الوحدة الواسعة التاريخية");
        wideControls++;
        Console.WriteLine($"حد واسع: أول={first} اتجاه={step} حجم={n} مرجع={expected} ضابط={control}");
    }
}

foreach (int t in new[] { -1, 1 })
{
    var reference = NormativeScroll.AskBowl(NormativeScroll.Sauce(0, t), 2, 21);
    var actual = manager.EvaluateBowlQuestion(0, t, 2, 21);
    Require(actual.First == reference.First && actual.DirectionStep == reference.DirectionStep,
        "مطابقة سؤال الإنتاج مع المرجع");
    foreach (var n in new[] { m + 1, m * m })
    {
        var expected = NormativeScroll.ChooseRank(reference, n);
        if (ExpectedRejection(() => { _ = manager.ExecuteOriginalRankPatch13(0, t, 2, 21, n); },
            "مدخلات الرقعة الأصلية 13 غير صالحة.", "رفض المدير للحجم الواسع"))
            productionRejections++;
        Require(ExpectedRejection(() => { _ = CalendarDateSpaghetti.EvaluateOriginalRankPatch13(0, t, 2, 21, n); },
            "مدخلات الرقعة الأصلية 13 غير صالحة.", "رفض المدخل العام للحجم الواسع"),
            "حارس المدخل العام");
        var control = historicalWide.Patch(actual, n);
        Require(control == expected, "ضابط واسع على جواب الإنتاج");
        productionControls++;
        Console.WriteLine($"إنتاج واسع: يوم={t} أول={actual.First} اتجاه={actual.DirectionStep} حجم={n} مرجع={expected} ضابط={control}");
    }
}

Console.WriteLine($"الاكتشاف الأصلي 14: قصير={shortMatches} رفض_واسع={wideRejections} ضابط_واسع={wideControls} رفض_إنتاج={productionRejections} ضابط_إنتاج={productionControls} إخفاقات={unexpected}");
return shortMatches == 12 && wideRejections == 18 && wideControls == 18 &&
    productionRejections == 4 && productionControls == 4 && unexpected == 0 ? 1 : 2;
