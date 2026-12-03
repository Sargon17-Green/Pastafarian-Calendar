function run_post55_patch24_polynomial(mode,varargin)
% QA-only Post55 work. "oracle" is a separate verification process; the
% production "variant" mode never adds tests/oracle or invokes an external engine.
switch lower(mode)
    case 'prefix'
        runPrefix(varargin{:});
    case 'oracle'
        runOracle(varargin{:});
    case 'gate'
        runGate(varargin{:});
    case 'variant'
        runVariant(varargin{:});
    otherwise
        error('QA:UnknownMode','Unknown mode: %s',mode);
end
end

function runPrefix(src,out,sourceSha)
pathInfo=prepareFreshPath({src});
families=0;
wordsTotal=0;
prefixIntervals=0;
sampledRanks=0;
for k=1:4
    for code=0:(3^k-1)
        L=1+mod(floor(code./(3.^(0:k-1))),3);
        if sum(L)>10
            continue
        end
        words=enumerateLegalWords(L);
        family=pastafari.WholeMonthWeavingFamily(L);
        reverseCount=family.count();
        polynomial=pastafari.WholeMonthWeavingFamilyPolynomial(L);
        assert(polynomial.count()==reverseCount,'QA:PolynomialCountMismatch');
        prefixTotal=pastafari.countWholeWeavingAllUnopenedWavefront(L);
        bruteCount=pastafari.BigInt(size(words,1));
        assert(reverseCount==prefixTotal && prefixTotal==bruteCount, ...
            'QA:WholeWeaveCountMismatch','Reverse, prefix-wavefront and brute counts differ.');

        % Check every distinct legal prefix interval against the independent
        % lexicographic enumerator. This exercises the prefix-completion route.
        seen=containers.Map('KeyType','char','ValueType','logical');
        prefixes={[]};
        N=sum(L);
        for r=1:size(words,1)
            for depth=1:N
                prefix=words(r,1:depth);
                key=sprintf('%d,',prefix);
                if ~isKey(seen,key)
                    seen(key)=true;
                    prefixes{end+1}=prefix; %#ok<AGROW>
                end
            end
        end
        for p=1:numel(prefixes)
            prefix=prefixes{p};
            if isempty(prefix)
                mask=true(size(words,1),1);
            else
                mask=all(words(:,1:numel(prefix))==prefix,2);
            end
            indices=find(mask);
            [firstRank,lastRank,cursor]=pastafari.rankGeneralWeavePrefix( ...
                L,L,0,0,prefix,'joint');
            assert(firstRank==pastafari.BigInt(indices(1)) && ...
                lastRank==pastafari.BigInt(indices(end)) && ...
                cursor.count==pastafari.BigInt(numel(indices)), ...
                'QA:PrefixIntervalMismatch','Prefix completion interval differs from brute oracle.');
            prefixIntervals=prefixIntervals+1;
        end

        % Sample the reverse-suffix unrank at first, middle and last ranks.
        ranks=unique([1 ceil(size(words,1)/2) size(words,1)]);
        for r=ranks
            actual=family.itemAt1(pastafari.BigInt(r));
            assert(isequal(double(actual(:).'),double(words(r,:))), ...
                'QA:ReverseUnrankMismatch','Reverse-suffix unrank differs from brute oracle.');
            assert(isequal(polynomial.itemAt1(pastafari.BigInt(r)),double(words(r,:))), ...
                'QA:PolynomialUnrankMismatch');
            [adjoint,cursor]=polynomial.prefixAt1(pastafari.BigInt(r),N);
            assert(isequal(adjoint,double(words(r,:))) && cursor.done && ...
                cursor.count==pastafari.BigInt(1) && cursor.rank==pastafari.BigInt(1), ...
                'QA:AdjointUnrankMismatch');
            sampledRanks=sampledRanks+1;
        end
        families=families+1;
        wordsTotal=wordsTotal+size(words,1);
    end
end
pass=(families==115 && wordsTotal==1408 && prefixIntervals>0 && sampledRanks>0);
report=struct('project_id','PC-BRANCH-MATLAB-POLSKI','source_sha',sourceSha, ...
    'source_only_path_pass',pathInfo.pass,'source_path',src, ...
    'family_count',families,'word_count',wordsTotal, ...
    'prefix_interval_count',prefixIntervals,'sampled_reverse_unranks',sampledRanks, ...
    'polynomial_and_adjoint_sampled_ranks',sampledRanks,'pass',pass);
writeJson(fullfile(out,'prefix-correspondence.json'),report);
assert(pass,'QA:PrefixCorrespondenceFailed','Prefix correspondence audit failed.');
disp(jsonencode(report));
end

function runOracle(sourceRoot,out,sourceSha)
src=fullfile(sourceRoot,'src');
oracleDir=fullfile(sourceRoot,'tests','oracle');
pathInfo=prepareFreshPath({src,oracleDir});
assert(~isempty(which('normative_oracle')),'QA:OracleMissing','Normative oracle is not on the oracle process path.');
calculationA=-15055671;
calculationB=-15055670;
firstDay=-15057702;
lastDay=-15053459;
pairs={ ...
    'calcA_first_inside',calculationA,firstDay; ...
    'calcA_first_inside_repeat',calculationA,firstDay; ...
    'calcA_close_gate',calculationA,lastDay; ...
    'calcA_open_gate',calculationA,firstDay-1; ...
    'calcB_calculation_day',calculationB,calculationB; ...
    'calcB_calculation_day_repeat',calculationB,calculationB; ...
    'calcB_close_gate',calculationB,lastDay; ...
    'calcB_open_gate',calculationB,firstDay-1};
cases=repmat(struct('id','','calculation_day',0,'target_day',0,'fields',{{}}),1,size(pairs,1));
lastCalculationDay=[];
expectedCache=containers.Map('KeyType','char','ValueType','any');
for k=1:size(pairs,1)
    caseId=pairs{k,1};
    calculationDay=pairs{k,2};
    targetDay=pairs{k,3};
    if isempty(lastCalculationDay) || calculationDay~=lastCalculationDay
        normative_oracle('resetGates');
        lastCalculationDay=calculationDay;
    end
    cacheKey=sprintf('%.0f|%.0f',calculationDay,targetDay);
    if isKey(expectedCache,cacheKey)
        fields=expectedCache(cacheKey);
    else
        oracleResult=normative_oracle('calendar',calculationDay,targetDay);
        fields={char(oracleResult{1}),char(oracleResult{2}), ...
            char(oracleResult{3}),char(oracleResult{4}),char(oracleResult{5})};
        assert(numel(fields)==5);
        expectedCache(cacheKey)=fields;
    end
    cases(k)=struct('id',caseId,'calculation_day',calculationDay, ...
        'target_day',targetDay,'fields',{fields});
end
report=struct('project_id','PC-BRANCH-MATLAB-POLSKI','source_sha',sourceSha, ...
    'oracle_process_only',true,'oracle_path',oracleDir, ...
    'oracle_path_isolated',pathInfo.pass,'cases',cases);
writeJson(fullfile(out,'expected.json'),report);
disp(jsonencode(struct('ORACLE_EXPECTED_CASES',numel(cases),'source_sha',sourceSha)));
end

function runGate(variantSrc,out,variant,sourceSha)
pathInfo=prepareFreshPath({variantSrc});
targets=[-15055672 -15055670 -15055672 -15055670];
gaps=cell(1,numel(targets));
seconds=zeros(1,numel(targets));
for k=1:numel(targets)
    t=tic;
    gaps{k}=char(pastafari.GateQuestionEngine.gapForQuestionDay( ...
        pastafari.BigInt(targets(k))));
    seconds(k)=toc(t);
end
assert(isequal(gaps,{'503','345','503','345'}), ...
    'QA:GateTimingOutputMismatch','Direct gate timing outputs differ.');
report=struct('project_id','PC-BRANCH-MATLAB-POLSKI','source_sha',sourceSha, ...
    'variant',variant,'source_only_path_pass',pathInfo.pass, ...
    'targets',targets,'gaps',{gaps},'seconds',seconds);
writeJson(fullfile(out,'gate-timing.json'),report);
disp(jsonencode(report));
end

function runVariant(variantSrc,out,expectedPath,variant,sourceSha)
pathInfo=prepareFreshPath({variantSrc});
setenv('PASTAFARI_STAGE54_DIAGNOSTICS','1');
assert(isempty(which('normative_oracle')), ...
    'QA:OracleLeakedIntoRuntime','Oracle code is present on production runtime path.');
assert(strcmp(which('calendarDateSpaghetti'),fullfile(variantSrc,'calendarDateSpaghetti.m')), ...
    'QA:WrongCalendarEntryPoint','Public calendar entrypoint did not resolve to variant source.');
assert(strcmp(which('pastafari.BigInt'),fullfile(variantSrc,'+pastafari','BigInt.m')), ...
    'QA:WrongBigInt','BigInt did not resolve to variant source.');

wrapperText=fileread(fullfile(variantSrc,'calendarDateSpaghetti.m'));
expectedWrapper=[strjoin({ ...
    'function result = calendarDateSpaghetti(calculationDay, targetDay)'; ...
    '% Produkcyjna funkcja kalendarza po etapie 54.'; ...
    '% Wszystkie 26 historycznych defect/patch pairs pozostają fizycznie obecne,'; ...
    '% a finalMonsterIntegration łączy je w jedną autorytatywną trasę.'; ...
    ''; ...
    'pastafari.ValidationManager.requireExactIntegerInput(calculationDay);'; ...
    'pastafari.ValidationManager.requireExactIntegerInput(targetDay);'; ...
    ''; ...
    'ctx = pastafari.MonsterContext(calculationDay, targetDay);'; ...
    'ctx.metrics = pastafari.MetricsShell.bump( ...'; ...
    '    ctx.metrics, ''calendar.bootstrap.calls'');'; ...
    'ctx = pastafari.MonsterDispatcher.dispatch(ctx, @bootstrapHandler);'; ...
    '[ctx, result] = pastafari.finalMonsterIntegration( ...'; ...
    '    ctx, calculationDay, targetDay); %#ok<ASGLU>'; ...
    ''; ...
    '    function inner = bootstrapHandler(inner)'; ...
    '        inner.phase = ''BOOTSTRAP_READY'';'; ...
    '        inner.status = ''FINAL_INTEGRATION_READY'';'; ...
    '        inner.diagnostics{end + 1} = ...'; ...
    '            [''Neutralny bootstrap przekazuje sterowanie do '', ...'; ...
    '             ''finalMonsterIntegration.''];'; ...
    '    end'; ...
    'end'},newline),newline];
assert(strcmp(wrapperText,expectedWrapper), ...
    'QA:PublicWrapperContractChanged','The public wrapper no longer matches the exact source-locked wrapper.');

expected=jsondecode(fileread(expectedPath));
assert(strcmp(expected.source_sha,sourceSha) && numel(expected.cases)==8, ...
    'QA:ExpectedOracleLockMismatch','Expected oracle case set or source lock differs.');
fid=fopen(fullfile(out,'matlab.pid'),'w'); assert(fid>=0);
fprintf(fid,'%d\n',feature('getpid')); fclose(fid);
tracePath=fullfile(out,'trace.log');
diary(tracePath);
diary on;
validCases=repmat(struct('id','','calculation_day',0,'target_day',0, ...
    'fields',{{}},'elapsed_seconds',0,'branch_trace',{{}}, ...
    'patch_ids',[],'diagnostics',{{}},'legacy_cache_hit',false, ...
    'legacy_cache_producer_executed',false),1,numel(expected.cases));
for k=1:numel(expected.cases)
    c=expected.cases(k).calculation_day;
    t=expected.cases(k).target_day;
    fprintf('PILOT_CASE_BEGIN id=%s calculation_day=%.0f target_day=%.0f\n', ...
        expected.cases(k).id,c,t);
    timer=tic;
    [ctx,result]=callFullProductionSequence(c,t);
    elapsed=toc(timer);
    fields={char(result{1}),char(result{2}),char(result{3}), ...
        char(result{4}),char(result{5})};
    expectedFields=toCellstr(expected.cases(k).fields);
    assert(isequal(fields,expectedFields), ...
        'QA:ProductionOracleMismatch','Five-field production output differs from independent oracle.');
    branchTrace=toCellstr(ctx.branchTrace);
    diagnostics=toCellstr(ctx.diagnostics);
    patchTokens=regexp(strjoin(branchTrace,' '),'PATCH[_ ](\d{1,2})','tokens');
    patchIds=[];
    for q=1:numel(patchTokens)
        patchIds(end+1)=str2double(patchTokens{q}{1}); %#ok<AGROW>
    end
    patchIds=unique(patchIds);
    % PATCH 24 belongs to the guarded structure producer, not the warm hit.
    % PATCH 19 itself and the endpoint scars must execute on every call.
    guardPattern='^PATCH 19 rawHit=([01]), guardHit=([01]), recomputed=([01]); physical key nadal year\.number\.$';
    guardTokens=regexp(diagnostics,guardPattern,'tokens','once');
    guardTokens=guardTokens(~cellfun('isempty',guardTokens));
    assert(numel(guardTokens)==1,'QA:CacheGuardTrace','Expected exactly one PATCH 19 guard diagnostic.');
    guardFlags=str2double(guardTokens{1});
    rawHit=guardFlags(1); guardHit=guardFlags(2); recomputed=guardFlags(3);
    assert(guardHit+recomputed==1 && guardHit<=rawHit, ...
        'QA:CacheGuardTrace','Inconsistent PATCH 19 guard flags.');
    assert(all(ismember([1 19 25 26],patchIds)) && ...
        (ismember(24,patchIds)==logical(recomputed)), ...
        'QA:RequiredScarMissing','Required scars disagree with the guarded structure producer.');
    if k==1
        assert(rawHit==0 && recomputed==1,'QA:ColdCacheExpected','First case must build structure.');
    elseif endsWith(expected.cases(k).id,'_repeat')
        assert(rawHit==1 && guardHit==1 && recomputed==0, ...
            'QA:WarmCacheExpected','Repeated case must reuse guarded structure.');
    end
    fprintf('PILOT_CACHE_GUARD id=%s rawHit=%d guardHit=%d recomputed=%d patches=%s\n', ...
        expected.cases(k).id,rawHit,guardHit,recomputed,mat2str(patchIds));
    cacheHit=false;
    producerExecuted=false;
    if isobject(ctx) && isprop(ctx,'legacyYearCacheHit')
        cacheHit=logical(ctx.legacyYearCacheHit);
    elseif isstruct(ctx) && isfield(ctx,'legacyYearCacheHit')
        cacheHit=logical(ctx.legacyYearCacheHit);
    end
    if isobject(ctx) && isprop(ctx,'legacyYearCacheProducerExecuted')
        producerExecuted=logical(ctx.legacyYearCacheProducerExecuted);
    elseif isstruct(ctx) && isfield(ctx,'legacyYearCacheProducerExecuted')
        producerExecuted=logical(ctx.legacyYearCacheProducerExecuted);
    end
    validCases(k)=struct('id',expected.cases(k).id, ...
        'calculation_day',c,'target_day',t,'fields',{fields}, ...
        'elapsed_seconds',elapsed,'branch_trace',{branchTrace}, ...
        'patch_ids',patchIds,'diagnostics',{diagnostics}, ...
        'legacy_cache_hit',cacheHit, ...
        'legacy_cache_producer_executed',producerExecuted);
    fprintf('PILOT_CASE_RESULT id=%s fields=%s\n',expected.cases(k).id,jsonencode(fields));
    fprintf('PILOT_CASE_END id=%s seconds=%.6f\n',expected.cases(k).id,elapsed);
end

% Exercise the actual public entrypoint after the wrapper-equivalent traced
% calls; this should be a warm call and must return the same five fields.
first=expected.cases(1);
timer=tic;
publicResult=calendarDateSpaghetti(first.calculation_day,first.target_day);
publicSeconds=toc(timer);
publicFields={char(publicResult{1}),char(publicResult{2}),char(publicResult{3}), ...
    char(publicResult{4}),char(publicResult{5})};
assert(isequal(publicFields,toCellstr(first.fields)), ...
    'QA:PublicWrapperOutputMismatch','Public calendarDateSpaghetti output differs from the traced full path.');
fprintf('PILOT_PUBLIC_WRAPPER seconds=%.6f fields=%s\n',publicSeconds,jsonencode(publicFields));

invalidSpecs={ ...
    struct('id','fractional_calculation','calculation_day',1.5,'target_day',first.target_day); ...
    struct('id','nan_target','calculation_day',first.calculation_day,'target_day',NaN); ...
    struct('id','vector_calculation','calculation_day',[1 2],'target_day',first.target_day); ...
    struct('id','text_target','calculation_day',first.calculation_day,'target_day','x')};
invalidCases=repmat(struct('id','','error_identifier',''),1,numel(invalidSpecs));
for k=1:numel(invalidSpecs)
    spec=invalidSpecs{k};
    identifier='';
    try
        calendarDateSpaghetti(spec.calculation_day,spec.target_day);
    catch ex
        identifier=ex.identifier;
    end
    assert(strcmp(identifier,'Pastafari:Validation:IntegerInput'), ...
        'QA:InvalidInputContractMismatch','Invalid input error contract differs.');
    invalidCases(k)=struct('id',spec.id,'error_identifier',identifier);
end
diary off;
report=struct('project_id','PC-BRANCH-MATLAB-POLSKI','source_sha',sourceSha, ...
    'variant',variant,'source_only_path_pass',pathInfo.pass, ...
    'variant_source_path',variantSrc,'valid_cases',validCases, ...
    'public_wrapper_seconds',publicSeconds,'public_wrapper_fields',{publicFields}, ...
    'invalid_cases',invalidCases);
writeJson(fullfile(out,'result.json'),report);
disp(jsonencode(struct('PRODUCTION_VARIANT_PASS',true,'variant',variant, ...
    'valid_cases',numel(validCases),'invalid_cases',numel(invalidCases), ...
    'source_sha',sourceSha)));
end

function [ctx,result]=callFullProductionSequence(calculationDay,targetDay)
% This is the exact sequence in calendarDateSpaghetti.m, exposed here only
% so QA can retain ctx.branchTrace and cache telemetry.
pastafari.ValidationManager.requireExactIntegerInput(calculationDay);
pastafari.ValidationManager.requireExactIntegerInput(targetDay);
ctx=pastafari.MonsterContext(calculationDay,targetDay);
ctx.metrics=pastafari.MetricsShell.bump(ctx.metrics,'calendar.bootstrap.calls');
ctx=pastafari.MonsterDispatcher.dispatch(ctx,@qaBootstrapHandler);
[ctx,result]=pastafari.finalMonsterIntegration(ctx,calculationDay,targetDay);
end

function ctx=qaBootstrapHandler(ctx)
ctx.phase='BOOTSTRAP_READY';
ctx.status='FINAL_INTEGRATION_READY';
ctx.diagnostics{end+1}=['Neutralny bootstrap przekazuje sterowanie do ', ...
    'finalMonsterIntegration.'];
end

function words=enumerateLegalWords(L)
N=sum(L);
words=zeros(0,N);
recurse(L,0,0,zeros(1,N),1);
    function recurse(remaining,openedUpTo,closedUpTo,prefix,position)
        if position>N
            words(end+1,:)=prefix; %#ok<AGROW>
            return
        end
        for monthId=1:numel(L)
            if remaining(monthId)<=0
                continue
            end
            if remaining(monthId)==L(monthId) && monthId~=openedUpTo+1
                continue
            end
            if remaining(monthId)==1 && monthId~=closedUpTo+1
                continue
            end
            nextRemaining=remaining;
            nextOpened=openedUpTo;
            nextClosed=closedUpTo;
            if remaining(monthId)==L(monthId)
                nextOpened=monthId;
            end
            nextRemaining(monthId)=nextRemaining(monthId)-1;
            if nextRemaining(monthId)==0
                nextClosed=monthId;
            end
            nextPrefix=prefix;
            nextPrefix(position)=monthId;
            recurse(nextRemaining,nextOpened,nextClosed,nextPrefix,position+1);
        end
    end
end

function info=prepareFreshPath(paths)
cd(tempdir);
restoredefaultpath;
for k=1:numel(paths)
    addpath(paths{k},'-begin');
end
entries=strsplit(path,pathsep);
workspace=getenv('GITHUB_WORKSPACE');
workspaceMask=cellfun(@(x)startsWith(x,workspace),entries);
workspaceEntries=entries(workspaceMask);
badEntries=workspaceEntries(~cellfun(@(x)any(strcmp(paths,x)),workspaceEntries));
pass=isempty(badEntries) && ~startsWith(pwd,workspace);
assert(pass,'QA:PathIsolationFailed','Unexpected workspace path entry in fresh MATLAB process.');
info=struct('pass',pass,'path_entries',{entries},'workspace_entries',{workspaceEntries});
end

function out=toCellstr(value)
if iscell(value)
    out=value(:)';
elseif isstring(value)
    out=cellstr(value(:))';
elseif ischar(value)
    out={value};
else
    out={};
end
end

function writeJson(path,value)
fid=fopen(path,'w','n','UTF-8');
assert(fid>=0,'QA:CannotWriteArtifact','Could not open JSON artifact.');
fwrite(fid,jsonencode(value),'char');
fprintf(fid,'\n');
fclose(fid);
end
