function run_scroll_tablet_variant(root,out,vectorsPath)
% QA only. Fresh MATLAB process per variant; no date/gate memoization.
maxNumCompThreads(1);
addpath(fullfile(root,'src'));
assert(strcmp(which('pastafari.BigInt'),fullfile(root,'src','+pastafari','BigInt.m')));
assert(strcmp(which('pastafari.GateQuestionEngine'),fullfile(root,'src','+pastafari','GateQuestionEngine.m')));
fid=fopen(fullfile(out,'matlab.pid'),'w'); assert(fid>=0);
fprintf(fid,'%d\n',feature('getpid')); fclose(fid);
v=jsondecode(fileread(vectorsPath));
% Measure first exact power from a fresh process; helper must actually execute.
a=pastafari.BigInt(2);
profile clear; profile on;
coldPower=char(a.powNonnegative(127));
profile off;
assert(strcmp(coldPower,'170141183460469231731687303715884105728'));
ft=profile('info'); ft=ft.FunctionTable;
mask=contains({ft.FunctionName},'GreatNumberTabletPatch') & contains({ft.FunctionName},'readPower');
tabletCalls=sum([ft(mask).NumCalls]);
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
inputs=cell(numel(v.remainders),1);
raw=cell(size(inputs)); saved=cell(size(inputs));
for k=1:numel(inputs)
    inputs{k}=pastafari.BigInt(v.remainders(k).input);
    ctx=pastafari.MonsterContext(pastafari.BigInt(0),pastafari.BigInt(0));
    [ctx,val]=pastafari.SaveCompatibilityRoute.call(ctx,inputs{k});
    raw{k}=char(ctx.legacyRemainderValue);
    saved{k}=char(val);
    assert(strcmp(raw{k},v.remainders(k).raw));
    assert(strcmp(saved{k},v.remainders(k).save));
    assert(strcmp(char(ctx.legacyRemainderInput),v.remainders(k).input));
    assert(strcmp(char(ctx.saveCandidate),saved{k}));
    assert(isequal(ctx.branchTrace(end-1:end),{'DISCOVERY_01_OLD_REMAINDER','PATCH_01_SAVE_PATCH'}));
    assert(ctx.metrics.discovery01_oldRemainder_calls==1 && ctx.metrics.patch01_savePatch_calls==1);
end
% Timed workload deliberately uses the unchanged old adapter.
N=4469; timings=zeros(1,3);
for trial=1:3
    t=tic;
    for j=1:N
        k=mod(j-1,numel(inputs))+1;
        assert(strcmp(char(pastafari.LegacyRemainderAdapter.oldRemainder(inputs{k})),raw{k}));
    end
    timings(trial)=toc(t);
end
targets=[-15055672,-15055670,-15055672,-15055670];
gaps=cell(1,4);
profile clear; profile on;
for j=1:numel(targets)
    gaps{j}=char(pastafari.GateQuestionEngine.gapForQuestionDay(pastafari.BigInt(targets(j))));
end
profile off;
ft=profile('info'); ft=ft.FunctionTable;
routes={'WorkCountsCompatibilityRoute','StoneTableCompatibilityRoute','HiddenCompatibilityRoute','VisibleDropCompatibilityRoute','GrindTableCompatibilityRoute','BowlPourCompatibilityRoute','BowlStirCompatibilityRoute','OrderAt46CompatibilityRoute','GeneralSelectionCompatibilityRoute'};
counts=zeros(1,numel(routes));
for j=1:numel(routes)
    mask=contains({ft.FunctionName},routes{j});
    counts(j)=sum([ft(mask).NumCalls]);
end
assert(all(counts==4),'QA:GateRoutes','Each repeated question must physically re-execute all nine routes');
assert(strcmp(gaps{1},gaps{3}) && strcmp(gaps{2},gaps{4}));
report=struct('powers',{powers},'raw',{raw},'saved',{saved},'invalid_errors',{errors},'targets',targets,'gaps',{gaps},'gate_route_counts',counts,'timing_seconds',timings,'save_scar_checks',numel(inputs),'tablet_calls',tabletCalls);
fid=fopen(fullfile(out,'report.json'),'w','n','UTF-8'); assert(fid>=0);
fprintf(fid,'%s\n',jsonencode(report)); fclose(fid);
disp('SCROLL_TABLET_VARIANT_NATIVE_COMPLETE');
end
