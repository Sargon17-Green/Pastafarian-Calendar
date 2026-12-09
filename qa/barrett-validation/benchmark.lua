-- Mezi A/B: menm travay postStir12 ak de chemen fallback apa.
local root,kind,vectorPath=assert(arg[1]),assert(arg[2]),assert(arg[3])
package.path=root.."/src/?.lua"
local B=require("bigint")
local P=require("post_stir_12")
local M=B.from("170141183460469231731687303715884105727")
local cases=assert(loadfile(vectorPath))()[kind]
assert(type(cases)=="table" and #cases>0)
local function work()
 local out={}
 for i,v in ipairs(cases) do
  if kind=="stir" then
   local bowls=P.execute(v)
   local fields={}
   for j=1,6 do fields[j]=tostring(bowls[j]) end
   out[i]=table.concat(fields,",")
  else
   out[i]=tostring(B.mod(B.from(v[1]),B.from(v[2])))
  end
 end
 return out
end
-- Chofaj pa nan mezi. Koleksyon menm jan sou chak pwosesis.
work()
collectgarbage("collect")
local started=os.clock()
local out=work()
local elapsed=os.clock()-started
assert(elapsed>=0)
print(string.format("CPU\t%.9f",elapsed))
for i,v in ipairs(out) do print("ROW\t"..i.."\t"..v) end
print("BENCHMARK_COMPLETE")
