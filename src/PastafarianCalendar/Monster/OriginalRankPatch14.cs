using System.Numerics;

namespace PastafarianCalendar.Monster;

// افترض المسار القديم أن الحجم لا يتجاوز M. يبقى حارسه شاهداً للاكتشاف 14.
// عدد المراتب والفضاء والعدد الأول شواهد ثابتة قبل السير على الحلقة.
public sealed record OriginalRankPatch14Result(
    int Places, BigInteger Space, BigInteger Initial, BigInteger Accepted,
    BigInteger RejectedCount, BigInteger Rank)
{
    public bool IsWide => Places > 1;
}

public sealed class OriginalRankPatch14
{
    private static readonly BigInteger M = (BigInteger.One << 127) - 1;
    private readonly OriginalRankPatch13 _short = new();
    private readonly AnswerStepZeroBasedPatchWrapper _answer = new();

    public OriginalRankPatch14Result Patch(LegacyBowlQuestionResult stream, BigInteger n)
    {
        if (stream is null || stream.First < 1 || stream.First > M ||
            stream.DirectionStep is not (1 or -1) || n < 1)
            throw new MonsterValidationException("تيار الرقعة الأصلية 14 أو حجم العائلة غير صالح.");

        if (n <= M)
        {
            var result = _short.Patch(stream, n);
            return new(1, M, stream.First, result.Accepted, result.RejectedCount, result.Rank);
        }
        return WideDetour(stream, n);
    }

    private OriginalRankPatch14Result WideDetour(LegacyBowlQuestionResult stream, BigInteger n)
    {
        // ترتيب الخانات المثبت في الغلاف الواسع التاريخي، مع حفظ شاهد الرفض هنا.
        var places = 0;
        BigInteger space = 1, initial = 1;
        while (space < n)
        {
            var digit = _answer.Patch(stream, places) - 1;
            initial += digit * space;
            space *= M;
            places++;
        }

        var limit = space / n * n;
        var accepted = initial;
        var rejected = BigInteger.Zero;
        if (initial > limit)
        {
            // الذيل المرفوض متصل. إلى الأمام ينتهي عند الالتفاف إلى 1،
            // وإلى الخلف ينتهي عند الحد نفسه. نحسب جميع خطوات ±1 على
            // العدد الواسع وحده، دون سؤال آخر أو إعادة توليد أي خانة.
            rejected = stream.DirectionStep == 1 ? space - initial + 1 : initial - limit;
            if (rejected <= 65536)
            {
                // سير حرفي محدود على حلقة العدد الواسع، مع اختبار الالتفاف.
                for (int i = 0; i < (int)rejected; i++)
                    accepted = 1 + (accepted - 1 + stream.DirectionStep) % space;
            }
            else
            {
                // نطوي الخطوات المتجانسة الطويلة مع حفظ عددها الدقيق.
                accepted = 1 + (initial - 1 + stream.DirectionStep * rejected) % space;
            }
        }
        if (accepted < 1 || accepted > limit)
            throw new MonsterValidationException("لم يصل العدد الواسع إلى أول قيمة مقبولة.");
        return new(places, space, initial, accepted, rejected, 1 + (accepted - 1) % n);
    }
}
