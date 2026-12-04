-- P01 QA overlay, source SHA cc31044a71c63703af5e65dfeebcb8898e351f04.
-- DO NOT EXECUTE while the execution hold applies.
local B = require("bigint")
local S = require("spaghetti")
local O = require("normative_oracle")
local fixtures = {
    {c=-15055671,t=-15055671,after46={"75889186878039028019471324488914741198","151810637036962106062465001141083319495","15379651586501264875022744138771274831","4359029223486597269321724924056678864","90481659114654005803740769407664931261","165857125102716895486490936659064386027"},order={1,4,3,2,6,5},final={"13710086806421223880731031937490081964","81852286036066060406046873582297086124","112945742450328456226811171499633423282","167467473211333549673527507471256235627","28439818234972600290217472325156448883","72294249845683550396464000298766001267"}},
    {c=-15055671,t=-15055670,after46={"2085289123238241473032401081824871563","116326654612525849912854611449279538120","94926761205354347565534223022776839670","15348047540992571188701349426692824231","65310280190637613809616763691440701608","162872953617238696444149421851927758812"},order={1,6,4,2,3,5},final={"131318331136258219843188672189790530336","137447819797734265481624900281683016216","37277508348127477959065294948894846967","5195590710963878543602761199133945625","7069006637622029991307475786919629041","94279025237069555609303644036335620500"}},
    {c=-15055671,t=-15055672,after46={"156280234565486938746023733735304260200","52163130506037828768789545340547523410","51929155289639410453555359714805025224","155211728131761144817641446391098660668","149510086380835798406259307018148417529","75325662839085335369553868937815840828"},order={3,6,1,4,2,5},final={"160432527691765941329386718117650888509","65287748456722943984266038693548619332","133546484963962022631869943751295911814","161562552033054482841421083081003406244","75375695003613715702198562520107854547","137240536112111877756245633965289020840"}},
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
