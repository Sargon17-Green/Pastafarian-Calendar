using System.Numerics;

namespace PastafarianCalendar.Monster;

// الرقعة الأصلية 13: عبور منطقة الرفض قبل استدعاء دالة الاختيار القديمة.
public sealed record OriginalRankPatch13Result(BigInteger Accepted, BigInteger RejectedCount, BigInteger Rank);

public sealed class OriginalRankPatch13
{
    private static readonly BigInteger M = (BigInteger.One << 127) - 1;
    private readonly AnswerStepZeroBasedPatchWrapper _answer = new();
    private readonly OriginalBiasedRankDiscovery13 _legacy = new();

    public OriginalRankPatch13Result Patch(LegacyBowlQuestionResult stream, BigInteger n)
    {
        if (stream is null || stream.First < 1 || stream.First > M ||
            stream.DirectionStep is not (1 or -1) || n < 1 || n > M)
            throw new MonsterValidationException("تيار الرقعة الأصلية أو حجم العائلة غير صالح.");

        var limit = M / n * n;
        var x = _answer.Patch(stream, BigInteger.Zero);
        var rejected = BigInteger.Zero;
        if (x > limit)
        {
            // منطقة الرفض متصلة؛ هذه المسافة تكافئ السير خطوةً خطوةً على الحلقة.
            rejected = stream.DirectionStep == 1 ? M - x + 1 : x - limit;
            x = _answer.Patch(stream, rejected);
        }
        if (x < 1 || x > limit)
            throw new MonsterValidationException("لم يبلغ التيار منطقة القبول.");
        // لا يُستدعى المسار المنحاز قبل إثبات القبول.
        return new OriginalRankPatch13Result(x, rejected, _legacy.BiasedLegacyPick(x, n));
    }
}
