function run_power127_variant(root, out, vectorsPath)
% Isolated native bounded arithmetic and warmed gate profile, not public pilot.
maxNumCompThreads(1);
addpath(fullfile(root,'src'));
assert(strcmp(which('pastafari.BigInt'),fullfile(root,'src','+pastafari','BigInt.m')));
assert(strcmp(which('pastafari.LegacyRemainderAdapter'),fullfile(root,'src','+pastafari','LegacyRemainderAdapter.m')));
assert(strcmp(which('pastafari.GateQuestionEngine'),fullfile(root,'src','+pastafari','GateQuestionEngine.m')));
fid=fopen(fullfile(out,'matlab.pid'),'w'); assert(fid>=0);
fprintf(fid,'%d\n',feature('getpid')); fclose(fid);
v=jsondecode(fileread(vectorsPath));
powers=cell(numel(v.powers),1);
for k=1:numel(v.powers)
    a=pastafari.BigInt(v.powers(k).base);
    powers{k}=char(a.powNonnegative(v.powers(k).exponent));
    assert(strcmp(powers{k},v.powers(k).expected));
end
a=pastafari.BigInt(2);
invalid={-1,0.5,NaN,[],[1 2],'127',true};
errors=cell(size(invalid));
for k=1:numel(invalid)
    try
        a.powNonnegative(invalid{k});
        error('QA:UnexpectedAcceptance','Invalid exponent accepted');
    catch ex
        errors{k}=ex.identifier;
        assert(strcmp(ex.identifier,'Pastafari:BigInt:BadExponent'));
    end
end
% Preserve finite numeric exponent types and exact value for the fast case.
for e={uint8(127),int32(127),single(127),double(127)}
    assert(strcmp(char(a.powNonnegative(e{1})),'170141183460469231731687303715884105728'));
end
inputs=cell(numel(v.remainders),1);
expected=cell(size(inputs));
for k=1:numel(inputs)
    inputs{k}=pastafari.BigInt(v.remainders(k).input);
    expected{k}=v.remainders(k).expected;
    assert(strcmp(char(pastafari.LegacyRemainderAdapter.oldRemainder(inputs{k})),expected{k}));
end
N=4469;
results=cell(N,1);
timings=zeros(1,3);
for trial=1:3
    t=tic;
    for j=1:N
        k=mod(j-1,numel(inputs))+1;
        results{j}=char(pastafari.LegacyRemainderAdapter.oldRemainder(inputs{k}));
    end
    timings(trial)=toc(t);
    for j=1:N
        assert(strcmp(results{j},expected{mod(j-1,numel(inputs))+1}));
    end
end
% Separate profile: same legacy route workload, not used for timing.
profile clear; profile on;
for j=1:N
    k=mod(j-1,numel(inputs))+1;
    pastafari.LegacyRemainderAdapter.oldRemainder(inputs{k});
end
profile off;
p=profile('info'); ft=p.FunctionTable;
names={'oldRemainder','powNonnegative'};
legacyCounts=zeros(1,2);
for k=1:2
    mask=contains({ft.FunctionName},names{k});
    legacyCounts(k)=sum([ft(mask).NumCalls]);
end
assert(all(legacyCounts==N));
% Prime one gate, then profile three distinct cache misses and three hits.
pastafari.GateQuestionEngine.clearCache();
foundation=-15055671;
pastafari.GateQuestionEngine.gapForQuestionDay(pastafari.BigInt(foundation-3));
targets=foundation+[-2,-1,1];
gaps=cell(1,3); cached=cell(1,3); missSeconds=zeros(1,3); hitSeconds=zeros(1,3);
profile clear; profile on;
for j=1:3
    gaps{j}=char(pastafari.GateQuestionEngine.gapForQuestionDay(pastafari.BigInt(targets(j))));
end
profile off;
p=profile('info'); ft=p.FunctionTable;
routes={'WorkCountsCompatibilityRoute','StoneTableCompatibilityRoute','HiddenCompatibilityRoute','VisibleDropCompatibilityRoute','GrindTableCompatibilityRoute','BowlPourCompatibilityRoute','BowlStirCompatibilityRoute','OrderAt46CompatibilityRoute','GeneralSelectionCompatibilityRoute'};
counts=zeros(1,numel(routes));
for j=1:numel(routes)
    mask=contains({ft.FunctionName},routes{j});
    counts(j)=sum([ft(mask).NumCalls]);
end
assert(all(counts>0));
for j=1:3
    t=tic;
    cached{j}=char(pastafari.GateQuestionEngine.gapForQuestionDay(pastafari.BigInt(targets(j))));
    hitSeconds(j)=toc(t);
end
assert(isequal(gaps,cached));
info=pastafari.GateQuestionEngine.cacheInfo();
assert(info.entries==4 && info.hits==3 && info.misses==4);
pastafari.GateQuestionEngine.clearCache();
for j=1:3
    t=tic;
    got=char(pastafari.GateQuestionEngine.gapForQuestionDay(pastafari.BigInt(targets(j))));
    missSeconds(j)=toc(t);
    assert(strcmp(got,gaps{j}));
end
pastafari.GateQuestionEngine.clearCache();
report=struct('powers',{powers},'invalid_errors',{errors},'legacy_results',{results},'legacy_seconds',timings,'legacy_counts',legacyCounts,'targets',targets,'gaps',{gaps},'gate_route_counts',counts,'cache',info,'gate_miss_seconds',missSeconds,'gate_hit_seconds',hitSeconds);
fid=fopen(fullfile(out,'report.json'),'w','n','UTF-8'); assert(fid>=0);
fprintf(fid,'%s\n',jsonencode(report)); fclose(fid);
disp('POWER127_VARIANT_NATIVE_COMPLETE');
end
