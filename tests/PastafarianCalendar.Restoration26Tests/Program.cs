using System.Numerics;
using PastafarianCalendar.Monster;
using PastafarianCalendar.Stage01Tests.Normative;

var dut = new OriginalBiasedRankDiscovery13();
var m = NormativeScroll.M;
int matched = 0, different = 0, unexpected = 0;
void Check(BigInteger first, int step, BigInteger n, bool expectDifference)
{
    var actual = dut.Choose(new LegacyBowlQuestionResult(first, step), n);
    var expected = NormativeScroll.ChooseRankShort(new AnswerStream(first, step), n);
    bool diff = actual != expected;
    if (diff) different++; else matched++;
    if (diff != expectDifference || actual < 1 || actual > n) unexpected++;
}
foreach (int step in new[] { -1, 1 })
{
    Check(1, step, 1, false);
    Check(m, step, m, false);
    var limit = m / 5 * 5;
    Check(limit - 1, step, 5, false);
    Check(limit, step, 5, false);
    // M mod 5 = 2؛ عند M تظهر المخالفة في الاتجاهين.
    Check(m, step, 5, true);
    // عند M، العائلة M-1 تقبل 1..M-1 فقط؛ اتجاه -1 مختلف.
    Check(m, step, m-1, step == -1);
}
int production = 0;
foreach (int t in new[] { -1, 0, 1 })
{
    var c = new BigInteger(0);
    var target = new BigInteger(t);
    var stream = NormativeScroll.AskBowl(NormativeScroll.Sauce(c, target), 2, 21);
    var actual = dut.Evaluate(c, target, 2, 21, 5);
    // هذه مقارنة لمسار الإنتاج القديم المنحاز مع الشاهد المستقل.
    var biased = (stream.First-1)%5+1;
    if(actual != biased) unexpected++;
    production++;
}
Console.WriteLine($"استعادة الاكتشاف 13: matches={matched} differences={different} production={production} unexpected={unexpected}");
if (matched != 9 || different != 3 || production != 3 || unexpected != 0) return 2;
// رمز 1 مقصود عند إثبات الانحراف؛ لا قبول للرقعة ولا تصحيح هنا.
return 1;
