using System.Numerics;
using PastafarianCalendar.Monster;
using PastafarianCalendar.Stage01Tests.Normative;

var dut = new OriginalBiasedRankDiscovery13();
var manager = new MonsterManager();
var m = NormativeScroll.M;
int matched = 0, different = 0, unexpected = 0, production = 0, productionRed = 0;
void Require(bool ok, string label)
{
    if (!ok) { unexpected++; Console.WriteLine("UNEXPECTED " + label); }
}
void Check(BigInteger first, int step, BigInteger n, bool expectDifference)
{
    var actual = dut.Choose(new LegacyBowlQuestionResult(first, step), n);
    var expected = NormativeScroll.ChooseRankShort(new AnswerStream(first, step), n);
    var limit = m / n * n;
    bool diff = actual != expected;
    if (diff) different++; else matched++;
    Require(diff == expectDifference && actual >= 1 && actual <= n &&
        (!diff || first > limit) && actual == (first - 1) % n + 1,
        "boundary");
    Console.WriteLine($"BOUNDARY first={first} step={step} n={n} limit={limit} actual={actual} oracle={expected}");
}
foreach (int step in new[] { -1, 1 })
{
    Check(1, step, 1, false);
    Check(m, step, m, false);
    var limit = m / 5 * 5;
    Check(limit - 1, step, 5, false);
    Check(limit, step, 5, false);
    Check(m, step, 5, true);
    Check(m, step, m-1, step == -1);
}
void CheckProduction(BigInteger c, BigInteger t, int bowl, int seal, BigInteger n,
    AnswerStream stream, bool expectDifference)
{
    var ctx = manager.ExecuteOriginalBiasedRankDiscovery13(c,t,bowl,seal,n);
    var actual = ctx.OriginalBiasedRank13Result;
    var expected = NormativeScroll.ChooseRankShort(stream,n);
    var limit = m/n*n;
    Require(ctx.Status=="ORIGINAL_BIASED_RANK_DISCOVERY13_COMPLETE" &&
        ctx.Phase==ctx.Status && ctx.OriginalBiasedRank13FamilySize==n &&
        ctx.PatchedBowlQuestionResult?.First==stream.First &&
        ctx.PatchedBowlQuestionResult?.DirectionStep==stream.DirectionStep &&
        ctx.BranchTrace.LastOrDefault()=="ORIGINAL_BIASED_RANK_DISCOVERY13" &&
        ctx.Metrics.TryGetValue("original.biased.rank13.dispatch",out var count) && count==1 &&
        ctx.PatchedShortFamilyRankResult is null && ctx.LegacyShortFamilyRankResult is null,
        "manager-context-dispatch");
    Require(actual==(stream.First-1)%n+1 &&
        (actual!=expected)==expectDifference && (!expectDifference || stream.First>limit),
        "production rank");
    if(expectDifference)
    {
        productionRed++;
        Require(dut.Evaluate(c,t,bowl,seal,n)==actual,"public entry");
    }
    production++;
    Console.WriteLine($"PRODUCTION c={c} t={t} bowl={bowl} seal={seal} first={stream.First} step={stream.DirectionStep} n={n} limit={limit} actual={actual} oracle={expected}");
}
bool found=false;
foreach(int t in new[]{-1,0,1})
{
    var c=BigInteger.Zero;
    var target=new BigInteger(t);
    var sauce=NormativeScroll.Sauce(c,target);
    CheckProduction(c,target,2,21,1,NormativeScroll.AskBowl(sauce,2,21),false);
    if(found) continue;
    // شاهد محدود من المرجع المستقل: رفض خطوة واحدة فقط، بلا حلقة ضخمة.
    foreach(int seal in new[]{21,31})
    {
        if(found) break;
        for(int bowl=1;bowl<=6;bowl++)
        {
            var stream=NormativeScroll.AskBowl(sauce,bowl,seal);
            var n=stream.First-1;
            if(stream.DirectionStep!=-1 || n<=m/2) continue;
            CheckProduction(c,target,bowl,seal,n,stream,true);
            found=true;
            break;
        }
    }
}
Require(found,"bounded production RED witness");
foreach(var invalid in new[]{BigInteger.Zero,m+1})
{
    try { _=manager.ExecuteOriginalBiasedRankDiscovery13(0,0,2,21,invalid); Require(false,"invalid family accepted"); }
    catch(MonsterValidationException) { }
}
Console.WriteLine($"RESTORATION26 matches={matched} differences={different} production={production} productionRed={productionRed} unexpected={unexpected}");
if(matched!=9 || different!=3 || production!=4 || productionRed!=1 || unexpected!=0) return 2;
// RED مقصود؛ لا يوجد تصحيح في هذا الاكتشاف.
return 1;
