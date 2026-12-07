using System.Numerics;

namespace PastafarianCalendar.Monster;

// استعادة الاكتشاف الثالث عشر الأصلي: اختيار منحاز قبل رفض المنطقة العليا.
// المسار التاريخي للفرع يبقى دون تعديل؛ لا تضاف رقعة الرفض هنا.
public sealed class OriginalBiasedRankDiscovery13
{
    private static readonly BigInteger M = (BigInteger.One << 127) - 1;

    public BigInteger BiasedLegacyPick(BigInteger x, BigInteger n)
    {
        if (x < 1 || x > M || n < 1 || n > M)
            throw new MonsterValidationException("قيم الاختيار المنحاز غير صالحة.");
        return (x - 1) % n + 1;
    }

    public BigInteger Choose(LegacyBowlQuestionResult stream, BigInteger n)
    {
        if (stream is null || stream.DirectionStep is not (1 or -1))
            throw new MonsterValidationException("تيار الاختيار غير صالح.");
        return BiasedLegacyPick(stream.First, n);
    }

    public BigInteger Evaluate(BigInteger calculationDay, BigInteger targetDay,
        int queriedBowlId, int seal, BigInteger n)
    {
        // سؤال فعلي من المسار الإنتاجي القائم؛ ليس قيمة متوقعة أو محاكاة.
        var stream = CalendarDateSpaghetti.EvaluateBowlQuestion(
            calculationDay, targetDay, queriedBowlId, seal);
        return Choose(stream, n);
    }
}
