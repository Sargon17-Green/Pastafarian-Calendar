-- Konpare de chèn prive san chanje package.loaded ni okenn fichye src/.
-- Sèl antre se liy TSV kontwol.py prepare. Pa itilize kòm konvètisè.
local root = assert(arg[1], "Rasin pwojè a manke")
local rep = root .. "/qa/scroll-double-subtract/"
local gran = "170141183460469231731687303715884105727"
local function liy(...)
    local t = {}
    for i = 1, select("#", ...) do t[i] = tostring((select(i, ...))) end
    io.write(table.concat(t, "\t"), "\n")
end
local function bit(ok)
    assert(type(ok) == "boolean")
    return ok and 1 or 0
end

-- Konpare eta, lis, metrik ak dyagnostik nan toude sans.
local function menm(a, b)
    assert(type(a) == type(b), "Kalite yo pa menm")
    if type(a) ~= "table" then
        assert(a == b, "Valè yo pa menm")
        return
    end
    for k, v in pairs(a) do menm(v, b[k]) end
    for k in pairs(b) do assert(a[k] ~= nil, "Gen yon kle anplis") end
end

local function chenn(kandida)
    local cache = {}
    local fichye = {
        bigint=true, monster_base=true, legacy_save=true, save_patch=true,
        legacy_biased_choice=true, short_choice_patch=true, double_subtract=true
    }
    local function chaje(non)
        assert(fichye[non], "Depandans enkoni")
        if cache[non] then return cache[non] end
        local env = setmetatable({}, {__index=_G})
        env.require = function(k)
            local matye = chaje(k)
            if k == "bigint" and cache[non .. "_fasad"] then
                return cache[non .. "_fasad"]
            end
            return matye
        end
        local baz = (non == "double_subtract") and rep or (root .. "/src/")
        local modil = assert(loadfile(baz .. non .. ".lua", "t", env))()
        cache[non] = modil
        return modil
    end
    local B = chaje("bigint")
    local M = B.from(gran)
    local function fasad(non)
        local f = setmetatable({}, {__index=B})
        cache[non .. "_fasad"] = f
        return f
    end

    -- Soustraksyon mande pou leve premye operann lan anvan diferans lan.
    local function retire(a, b)
        a, b = B.from(a), B.from(b)
        assert(B.compare(a, 0) >= 0 and B.compare(b, 0) >= 0, "Operann negatif")
        local n = 0
        if kandida then liy("D", a, b) end
        while B.compare(a, b) < 0 do
            assert(n < 64, "Depase limit QA pou adisyon M")
            local apre = B.add(a, M)
            if kandida then liy("A", a, apre) end
            a, n = apre, n+1
        end
        local r = B.sub(a, b)
        if kandida then liy("B", a, b, r) end
        return r
    end
    if kandida then
        local Q = chaje("double_subtract")
        local istorik = fasad("legacy_save")
        istorik.mod = function(x, m)
            assert(tostring(m) == gran, "Move divizè nan SAVE")
            local v, d = tostring(x), tostring(m)
            local r, t = Q.remainder(x, m)
            assert(v == tostring(x) and d == tostring(m), "Antre modifye")
            assert(t.method == "DOUBLING_DESCENDING_SUBTRACTION")
            assert(t.input == v and t.modulus == d and t.euclideanRemainder == tostring(r))
            liy("R", v, d, t.inputSign, t.absoluteInput, t.nextPower)
            for _, p in ipairs(t.doublingMultiples) do liy("P", p) end
            for _, e in ipairs(t.descendingSteps) do
                liy("T", e.multiple, e.before, bit(e.taken), e.after)
            end
            liy("F", t.absoluteRemainder, bit(t.signCorrection), r)
            return r
        end
        -- Mete baryè a nan modil k ap rele a. Menm N=M pase pa mod orijinal la.
        local ansyen = fasad("legacy_biased_choice")
        local kout = fasad("short_choice_patch")
        local function chwa(k)
            return function(x, n)
                local r = B.mod(x, n)
                liy(k, x, n, r)
                return r
            end
        end
        ansyen.mod = chwa("K")
        kout.mod = chwa("V")
        -- Nan answerAt, yon dezyèm operann negatif se deplasman -k.
        ansyen.add = function(a, b)
            if B.compare(b, 0) < 0 then return retire(a, B.neg(b)) end
            return B.add(a, b)
        end
    end
    local S = chaje("save_patch")
    local L = chaje("legacy_biased_choice")
    local C = chaje("short_choice_patch")
    local function aplike(op, x, y, z)
        if op == "R" then return S.execute(x) end
        if op == "D" then
            local v
            if kandida then v = retire(x, y) else v = B.sub(x, y) end
            -- Referans lan kenbe menm antre semantik apre adisyon yo.
            if not kandida then
                local n = 0
                while B.compare(v, 0) < 0 do
                    assert(n < 64, "Limit referans")
                    v, n = B.add(v, M), n+1
                end
            end
            return S.execute(v)
        end
        if op == "S" then return C.execute(x, tonumber(y), z) end
        assert(op == "L")
        return L.answerAt(x, tonumber(y), z)
    end
    return aplike
end

local a, b = chenn(false), chenn(true)
local nb = 0
for s in io.lines() do
    local id, op, x, y, z = s:match("^(%d+)\t([RDSL])\t([%-]?%d+)\t([%-]?%d+)\t(%d+)$")
    nb = nb+1
    assert(nb <= 322 and #s <= 256, "Ka deyò seri QA a")
    assert(id == tostring(nb), "Nimewo ka a pa nan lòd")
    liy("I", id, op, x, y, z)
    local ref, ca = a(op, x, y, z)
    local rez, cb = b(op, x, y, z)
    assert(tostring(ref) == tostring(rez))
    menm(ref, rez)
    menm(ca, cb)
    if cb then
        assert(cb.pendingSemanticState == nil and cb.rollbackSnapshot == nil)
        local t = cb.semanticState
        local tras = table.concat(cb.branchTrace, ",")
        if op == "S" then
            liy("S", rez, t.thresholdDecimal, t.acceptedAnswerDecimal,
                t.acceptedSampleIndexDecimal, t.logicallyRejectedCountDecimal,
                t.checkedRejectedSamples, bit(t.usedContiguousRejectionSkip),
                t.legacyRankDecimal, cb.commitToken, tras)
        else
            liy("Z", rez, t.inputDecimal, t.legacyResultDecimal, t.correction,
                cb.commitToken, tras)
        end
    else
        assert(op == "L")
        liy("L", rez)
    end
end
assert(nb == 322, "Seri a pa konplè")
liy("FIN", nb)
