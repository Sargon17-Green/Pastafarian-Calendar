using System.Numerics;
using PastafarianCalendar.Monster;
using PastafarianCalendar.Stage01Tests.Normative;

var patch = new OriginalRankPatch13();
var manager = new MonsterManager();
var m = NormativeScroll.M;
int boundary = 0, production = 0, unexpected = 0;
void Require(bool ok, string label)
{
    if (!ok) { unexpected++; Console.WriteLine("إخفاق غير متوقع: " + label); }
}
void Check(BigInteger first, int step, BigInteger n)
{
    var result = patch.Patch(new LegacyBowlQuestionResult(first, step), n);
    var expected = NormativeScroll.ChooseRankShort(new AnswerStream(first, step), n);
    Require(result.Rank == expected && result.Accepted >= 1 &&
        result.Accepted <= m / n * n, "حد القبول");
    boundary++;
}
foreach(int step in new[]{-1,1})
{
    Check(1,step,1);
    Check(m,step,m);
    var limit=m/5*5;
    Check(limit-1,step,5);
    Check(limit,step,5);
    Check(m,step,5);
    Check(m,step,m-1);
}
// حالة ذات منطقة رفض هائلة؛ المرجع التتابعي غير ملائم لها.
var wideN=m/2+1;
var forward=patch.Patch(new LegacyBowlQuestionResult(wideN+1,1),wideN);
var backward=patch.Patch(new LegacyBowlQuestionResult(m,-1),wideN);
Require(forward.Accepted==1 && forward.Rank==1 && forward.RejectedCount==m-wideN,
    "عبور أمامي طويل");
Require(backward.Accepted==wideN && backward.Rank==wideN && backward.RejectedCount==m-wideN,
    "عبور خلفي طويل");

void CheckProduction(BigInteger t, BigInteger n)
{
    var stream=NormativeScroll.AskBowl(NormativeScroll.Sauce(0,t),2,21);
    var ctx=manager.ExecuteOriginalRankPatch13(0,t,2,21,n);
    var expected=NormativeScroll.ChooseRankShort(stream,n);
    Require(ctx.Status=="ORIGINAL_RANK_PATCH13_COMPLETE" && ctx.Phase==ctx.Status &&
        ctx.OriginalBiasedRank13FamilySize==n && ctx.OriginalBiasedRank13Result is null &&
        ctx.PatchedBowlQuestionResult?.First==stream.First &&
        ctx.PatchedBowlQuestionResult?.DirectionStep==stream.DirectionStep &&
        ctx.OriginalRankPatch13Result?.Rank==expected &&
        ctx.BranchTrace.LastOrDefault()=="ORIGINAL_RANK_PATCH13" &&
        ctx.Metrics.TryGetValue("original.rank13.patch.dispatch",out var count) && count==1 &&
        ctx.PatchedShortFamilyRankResult is null && ctx.LegacyShortFamilyRankResult is null,
        "المدير والسياق والموزع");
    Require(CalendarDateSpaghetti.EvaluateOriginalRankPatch13(0,t,2,21,n)==expected,
        "المدخل العام");
    production++;
}
foreach(int t in new[]{-1,0,1}) CheckProduction(t,1);
var witness=NormativeScroll.AskBowl(NormativeScroll.Sauce(0,-1),2,21);
var witnessN=BigInteger.Parse("150908697184713242017923439250700492779");
Require(witness.First==witnessN+1 && witness.DirectionStep==-1,"الشاهد المثبت");
CheckProduction(-1,witnessN);
var corrected=patch.Patch(new LegacyBowlQuestionResult(witness.First,witness.DirectionStep),witnessN);
Require(corrected.Rank==witnessN && corrected.RejectedCount==1,"تصحيح الشاهد");
foreach(var n in new[]{BigInteger.Zero,m+1})
{
    try { _=manager.ExecuteOriginalRankPatch13(0,0,2,21,n); Require(false,"قبول حجم غير صالح"); }
    catch(MonsterValidationException) { }
}
foreach(int step in new[]{-2,0,2})
{
    try { _=patch.Patch(new LegacyBowlQuestionResult(1,step),1); Require(false,"قبول اتجاه غير صالح"); }
    catch(MonsterValidationException) { }
}
Console.WriteLine($"الرقعة الأصلية 13: حدود={boundary} إنتاج={production} إخفاقات={unexpected}");
return boundary==12 && production==4 && unexpected==0 ? 0 : 2;
