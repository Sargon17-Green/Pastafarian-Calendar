-- P01 QA overlay, source SHA cc31044a71c63703af5e65dfeebcb8898e351f04.
-- DO NOT EXECUTE while the execution hold applies.
local B = require("bigint")
local S = require("spaghetti")
local O = require("normative_oracle")
local fixtures = {
    {c=-15055671,t=-15055671,after46={"158647627791824705753458596359979774258","53737453411033753933621896344530133343","5850566851108052745653019732167070087","121053834370018962014234508229559060928","77488486037977078204305482951744071156","24212665747035624126930420082272675784"},order={4,5,2,3,6,1},final={"65286679584284972964194865805379907599","127720283375330263615328810127751035299","54364069496183805843611594721403108554","93072329024469476118876155742008280619","54867842942953573450868747713087920246","111207247632761530752404582123499651367"}},
    {c=-15055671,t=-15055670,after46={"107051074097176355754262714367053722988","89466380160588202474094285525326574884","90466305008735657131084416813618588815","132784998860334654281401896372237092062","53849270091210974966772516381617638630","47665396542908245495482541691358579831"},order={4,6,2,1,5,3},final={"70434042897387900551035702298758230041","151850866568206521277785993322419084200","46789989601168961860953147090427783906","59157232574390061342797286434713623158","58727783453082214425403502323380868121","90529134939564904389153387230745526261"}},
    {c=-15055671,t=-15055672,after46={"138285552666620738974869225976583881971","108024763862972869463401404684162252347","145878497861960763062743010294670952698","104815491736379899792119285733172954007","107429144753796066701589137044519166378","121684009036753261972767700291653091089"},order={6,2,4,1,5,3},final={"53617910026188644408785518956929829705","64099662087489283047126777093936773892","139643152190900062978826723281224579214","97190645139363776848883295392220726876","95665604875729659804961905020962896942","122469125164456629639876300862840789616"}},
}
local function check(actual, expected, label, numeric)
    assert(type(actual)=="table",label..": not a table")
    local n=0
    for k in pairs(actual) do
        assert(type(k)=="number" and math.type(k)=="integer" and k>=1 and k<=6,label..": invalid key")
        n=n+1
    end
    assert(n==6,label..": incorrect length")
    for i=1,6 do
        if numeric then
            assert(actual[i]==expected[i],label..": position "..i)
        else
            assert(B.compare(actual[i],B.from(expected[i]))==0,label..": bowl "..i)
        end
    end
end
for i,f in ipairs(fixtures) do
    local a=S.sauceSpaghetti(f.c,f.t)
    local o=O.sauce(f.c,f.t)
    check(a.bowls,f.final,"production final "..i,false)
    check(a.orderAtDrop46,f.order,"production order "..i,true)
    check(o.bowls,f.final,"normative final "..i,false)
    check(o.orderAtDrop46,f.order,"normative order "..i,true)
    local counts=O.workCounts(f.c,f.t)
    local hidden=O.buildHiddenDrops(counts,O.STONES)
    local visible=O.buildVisibleDrops(counts,O.STONES,hidden)
    local ob,oo=O.applyVisibleDropsToBowls(O.initialBowls(counts),visible,O.STONES)
    check(ob,f.after46,"normative after46 "..i,false)
    check(oo,f.order,"normative pre-stir order "..i,true)
    local _,context=S.visibleNeighborPatchProbe(f.c,f.t,1)
    check(context.semanticState.bowlsAfter46,f.after46,"production after46 "..i,false)
    check(context.semanticState.orderAtDrop46,f.order,"production pre-stir order "..i,true)
end
print("P01_FROZEN_SAUCE_DIFFERENTIAL=PASS pairs=3/3 fields=54/54 each implementation")
