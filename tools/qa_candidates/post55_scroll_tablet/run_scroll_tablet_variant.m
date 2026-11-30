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
routes={'WorkCountsCompatibilityRoute','StoneTableCompatibilityRoute','HiddenCompatibilityRoute','VisibleDropCompatibilityRoute','GrindTableCompatibilityRoute','BowlPourCompatibilityRoute','BowlStirCompatibilityRoute','OrderAt46CompatibilityRoute','GeneralSelectionCompatibilityRoute'};
% QA only: measure the direct caller->callee edges separately for each question.
% The old substring sum conflated all profiler entries with a matching name.
% Keep raw profiler tables even if names/edges are absent or a gate fails.
countsByQuestion=zeros(numel(targets),numel(routes));
parentsByQuestion=zeros(1,numel(targets));
for j=1:numel(targets)
    profile clear; profile on;
    gaps{j}=char(pastafari.GateQuestionEngine.gapForQuestionDay(pastafari.BigInt(targets(j))));
    profile off;
    ft=profile('info'); ft=ft.FunctionTable;
    names={ft.FunctionName};
    parent=find(~cellfun('isempty',regexp(names,'(^|[.>/])GateQuestionEngine[.>/]gapForQuestionDay$','once')));
    parentsByQuestion(j)=numel(parent);
    if numel(parent)==1 && ft(parent).NumCalls==1
        children=ft(parent).Children;
        for k=1:numel(children)
            idx=children(k).Index;
            if idx<1 || idx>numel(ft), continue; end
            for q=1:numel(routes)
                pattern=['(^|[.>/])',routes{q},'[.>/]call$'];
                if ~isempty(regexp(names{idx},pattern,'once'))
                    countsByQuestion(j,q)=countsByQuestion(j,q)+children(k).NumCalls;
                end
            end
        end
    end
    % Persist exact names, call counts and call graph before enforcing gates.
    rawProfile=struct('target',targets(j),'gap',gaps{j},'function_table',{ft}, ...
        'parent_matches',parent,'route_counts',countsByQuestion(j,:));
    fid=fopen(fullfile(out,sprintf('gate-profile-%d.json',j)),'w','n','UTF-8'); assert(fid>=0);
    fprintf(fid,'%s\n',jsonencode(rawProfile)); fclose(fid);
end
counts=sum(countsByQuestion,1);
fid=fopen(fullfile(out,'gate-counts.json'),'w','n','UTF-8'); assert(fid>=0);
fprintf(fid,'%s\n',jsonencode(struct('targets',targets,'routes',{routes}, ...
    'parent_matches',parentsByQuestion,'counts_by_question',countsByQuestion))); fclose(fid);
assert(all(parentsByQuestion==1) && all(countsByQuestion(:)==1) && all(counts==4), ...
    'QA:GateRoutes','Each repeated question must physically re-execute all nine direct routes');
assert(strcmp(gaps{1},gaps{3}) && strcmp(gaps{2},gaps{4}));
report=struct('powers',{powers},'raw',{raw},'saved',{saved},'invalid_errors',{errors},'targets',targets,'gaps',{gaps},'gate_route_counts',counts,'timing_seconds',timings,'save_scar_checks',numel(inputs),'tablet_calls',tabletCalls);
fid=fopen(fullfile(out,'report.json'),'w','n','UTF-8'); assert(fid>=0);
fprintf(fid,'%s\n',jsonencode(report)); fclose(fid);
disp('SCROLL_TABLET_VARIANT_NATIVE_COMPLETE');
end
