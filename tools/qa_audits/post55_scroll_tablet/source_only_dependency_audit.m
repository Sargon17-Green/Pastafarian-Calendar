function source_only_dependency_audit(src,out,sourceSha)
% QA-only audit. The MATLAB process is reset to MATLAB defaults plus src only.
maxNumCompThreads(1);
assert(isfolder(src) && isfolder(out));
fid=fopen(fullfile(out,'matlab.pid'),'w'); assert(fid>=0);
fprintf(fid,'%d\n',feature('getpid')); fclose(fid);

% Leave the repository working directory and remove every inherited path.
cd(tempdir);
restoredefaultpath;
addpath(src,'-begin');
pathEntries=strsplit(path,pathsep);
workspace=getenv('GITHUB_WORKSPACE');
workspaceEntries=pathEntries(startsWith(pathEntries,workspace));
badWorkspaceEntries=workspaceEntries(~strcmp(workspaceEntries,src));
pathPass=isempty(badWorkspaceEntries) && ~startsWith(pwd,workspace);

% Enumerate the complete source tree.
allEntries=dir(fullfile(src,'**','*'));
allEntries=allEntries(~[allEntries.isdir]);
allPaths=arrayfun(@(x)fullfile(x.folder,x.name),allEntries,'UniformOutput',false);
mMask=endsWith({allEntries.name},'.m');
mFiles=allEntries(mMask);
nonMFiles=allPaths(~mMask);
packageDir=fullfile(src,'+pastafari');
packageFiles=dir(fullfile(packageDir,'*.m'));
packageNames=cellfun(@(x)x(1:end-2),{packageFiles.name},'UniformOutput',false);

% Every package entry must resolve to the exact pinned source file.
lookupFailures={};
for k=1:numel(packageFiles)
    expected=fullfile(packageDir,packageFiles(k).name);
    actual=which(['pastafari.' packageNames{k}]);
    if isempty(actual) || ~strcmp(actual,expected)
        lookupFailures{end+1}=struct('name',packageNames{k},'expected',expected,'actual',actual); %#ok<AGROW>
    end
end

% Static executable-surface scan and package-qualified dependency edges.
forbiddenPatterns={ ...
    '\bsystem2?\s*\(', '\b(unix|dos)\s*\(', '(?m)^\s*!', ...
    '\bmex\s*\(', '\b(loadlibrary|calllib)\s*\(', ...
    '\b(javaObject|javaMethod|javaaddpath|javaaddjar|actxserver)\s*\(', ...
    '\bpy\.', '\bpyenv\s*\(', '\bNET\.addAssembly', ...
    '\b(eval|evalin|feval|str2func)\s*\(', '\bcoder\.ceval', ...
    '\b(webread|webwrite|urlread|urlwrite)\s*\(', ...
    '\b(tcpclient|udpport|serialport)\s*\(', ...
    '\b(fopen|fileread|fread|fwrite)\s*\(', ...
    '\b(readtable|readmatrix|readcell|readstruct|writetable|writematrix|writecell)\s*\(', ...
    '\b(load|save|copyfile|movefile|delete|mkdir|rmdir|tempname)\s*\(', ...
    '\b(addpath|restoredefaultpath)\s*\(', '\brun\s*\('};
forbiddenHits={};
packageEdges={};
unresolvedPackageRefs={};
for k=1:numel(mFiles)
    filePath=fullfile(mFiles(k).folder,mFiles(k).name);
    sourceText=fileread(filePath);
    relPath=erase(filePath,[src filesep]);
    for p=1:numel(forbiddenPatterns)
        starts=regexp(sourceText,forbiddenPatterns{p});
        for q=1:numel(starts)
            lineNo=1+sum(sourceText(1:starts(q)-1)==newline);
            forbiddenHits{end+1}=struct('file',relPath,'line',lineNo,'pattern',forbiddenPatterns{p}); %#ok<AGROW>
        end
    end
    refs=regexp(sourceText,'pastafari\.([A-Za-z]\w*)','tokens');
    [~,fromName]=fileparts(mFiles(k).name);
    for q=1:numel(refs)
        target=refs{q}{1};
        packageEdges{end+1}=[fromName ' -> ' target]; %#ok<AGROW>
        if ~any(strcmp(packageNames,target))
            unresolvedPackageRefs{end+1}=struct('from',relPath,'target',target); %#ok<AGROW>
        end
    end
end

% MATLAB's own dependency analyzer computes the transitive closure from
% every source file. Dependencies outside src must be part of matlabroot.
dependencyErrors={};
externalDependencies={};
allDependencies={};
productNames={};
for k=1:numel(mFiles)
    rootFile=fullfile(mFiles(k).folder,mFiles(k).name);
    try
        [requiredFiles,products]=matlab.codetools.requiredFilesAndProducts(rootFile);
        if iscell(requiredFiles)
            requiredFiles=requiredFiles(:)';
        elseif isstring(requiredFiles)
            requiredFiles=cellstr(requiredFiles(:))';
        elseif ischar(requiredFiles)
            requiredFiles={requiredFiles};
        else
            error('QA:UnexpectedDependencyType','Unexpected requiredFiles type: %s',class(requiredFiles));
        end
        allDependencies=[allDependencies requiredFiles]; %#ok<AGROW>
        for q=1:numel(requiredFiles)
            dep=requiredFiles{q};
            inSource=strcmp(dep,src) || startsWith(dep,[src filesep]);
            inMatlab=strcmp(dep,matlabroot) || startsWith(dep,[matlabroot filesep]);
            if ~(inSource || inMatlab)
                externalDependencies{end+1}=dep; %#ok<AGROW>
            end
        end
        if isstruct(products) && isfield(products,'Name')
            productNames=[productNames {products.Name}]; %#ok<AGROW>
        elseif isstring(products)
            productNames=[productNames cellstr(products(:))']; %#ok<AGROW>
        elseif iscell(products)
            productNames=[productNames products]; %#ok<AGROW>
        end
    catch ex
        dependencyErrors{end+1}=struct('file',rootFile,'identifier',ex.identifier,'message',ex.message); %#ok<AGROW>
    end
end
allDependencies=unique(allDependencies);
externalDependencies=unique(externalDependencies);
productNames=unique(productNames);

% Fresh-process source-only runtime smoke through the complete gate engine.
targets=[-15055672 -15055670];
gaps=cell(1,numel(targets));
for k=1:numel(targets)
    gaps{k}=char(pastafari.GateQuestionEngine.gapForQuestionDay(pastafari.BigInt(targets(k))));
end
runtimePass=isequal(gaps,{'503','345'});

report=struct( ...
    'project_id','PC-BRANCH-MATLAB-POLSKI', ...
    'source_sha',sourceSha, ...
    'matlab_release',version('-release'), ...
    'matlabroot',matlabroot, ...
    'working_directory',pwd, ...
    'source_path',src, ...
    'path_entries',{pathEntries}, ...
    'source_only_path_pass',pathPass, ...
    'source_file_count',numel(mFiles), ...
    'non_m_source_files',{nonMFiles}, ...
    'package_entry_count',numel(packageFiles), ...
    'package_lookup_failures',{lookupFailures}, ...
    'package_reference_edge_count',numel(packageEdges), ...
    'package_reference_edges',{unique(packageEdges)}, ...
    'unresolved_package_references',{unresolvedPackageRefs}, ...
    'forbidden_call_sites',{forbiddenHits}, ...
    'dependency_roots_analyzed',numel(mFiles), ...
    'dependency_errors',{dependencyErrors}, ...
    'dependency_closure_file_count',numel(allDependencies), ...
    'external_dependencies',{externalDependencies}, ...
    'matlab_products',{productNames}, ...
    'runtime_targets',targets, ...
    'runtime_gaps',{gaps}, ...
    'runtime_smoke_pass',runtimePass);
pass=pathPass && numel(mFiles)==125 && isempty(nonMFiles) && ...
    isempty(lookupFailures) && isempty(unresolvedPackageRefs) && ...
    isempty(forbiddenHits) && isempty(dependencyErrors) && ...
    isempty(externalDependencies) && runtimePass;
report.pass=pass;
fid=fopen(fullfile(out,'dependency-audit.json'),'w','n','UTF-8'); assert(fid>=0);
fwrite(fid,jsonencode(report),'char'); fprintf(fid,'\n'); fclose(fid);
disp(jsonencode(struct('SOURCE_ONLY_DEPENDENCY_AUDIT_PASS',pass, ...
    'source_files',numel(mFiles),'dependency_roots',numel(mFiles), ...
    'dependency_closure_files',numel(allDependencies), ...
    'package_edges',numel(unique(packageEdges)), ...
    'runtime_gaps',{gaps})));
assert(pass,'QA:SourceOnlyDependencyAudit','Source-only dependency audit failed; inspect dependency-audit.json');
end
