-module(stage52_profile_v2).
-export([run/0]).

two_digits(N) when N < 10 -> "0" ++ integer_to_list(N);
two_digits(N) -> integer_to_list(N).

test_modules() ->
    [bootstrap_test, bootstrap_validation_boundaries_test] ++
    [list_to_atom("discovery_" ++ two_digits(N) ++ "_test") || N <- lists:seq(1, 47)] ++
    [pastafari_date_converter_test, patch_01_test, patch_02_test,
     source_catalog_freeze_test, 'reference@sauce'].

test_functions() ->
    lists:sort(lists:flatmap(fun(M) ->
        case code:ensure_loaded(M) of
            {module, M} ->
                [{M, F} || {F, 0} <- M:module_info(exports),
                           lists:suffix("_test", atom_to_list(F))];
            Error ->
                erlang:error({test_module_load_failed, M, Error})
        end
    end, test_modules())).

profile_modules() ->
    [M || {M, _} <- code:all_loaded(),
          lists:prefix("pastafari@", atom_to_list(M)) orelse
          lists:prefix("reference@", atom_to_list(M))].

install() ->
    Modules = profile_modules(),
    io:format("STAGE52_TRACE_MODULES count=~p~n", [length(Modules)]),
    lists:foreach(fun(M) ->
        N = erlang:trace_pattern({M, '_', '_'}, true, [call_time]),
        io:format("STAGE52_TRACE_INSTALL module=~p matched=~p~n", [M, N])
    end, Modules).

uninstall() ->
    lists:foreach(fun(M) ->
        erlang:trace_pattern({M, '_', '_'}, false, [call_time])
    end, profile_modules()).

stats(Pid) ->
    lists:flatmap(fun(M) ->
        lists:filtermap(fun({F, A}) ->
            case erlang:trace_info({M, F, A}, call_time) of
                {call_time, Rows} when is_list(Rows) ->
                    case lists:keyfind(Pid, 1, Rows) of
                        {Pid, Calls, Sec, Usec} when Calls > 0 ->
                            {true, {M, F, A, Calls, Sec * 1000000 + Usec}};
                        _ -> false
                    end;
                _ -> false
            end
        end, M:module_info(functions))
    end, profile_modules()).

measure(M, F, Mode, Limit) ->
    Parent = self(),
    Tag = make_ref(),
    {Pid, Mon} = spawn_monitor(fun() ->
        case Mode of profilo -> 1 = erlang:trace(self(), true, [call]); pura -> ok end,
        T0 = erlang:monotonic_time(microsecond),
        Outcome = try apply(M, F, []) of
            _ -> sukcesis
        catch C:R:S -> {malsukcesis, C, R, S}
        end,
        Us = erlang:monotonic_time(microsecond) - T0,
        Parent ! {Tag, Us, Outcome},
        receive {Tag, haltu} -> ok end
    end),
    TStart = erlang:monotonic_time(microsecond),
    {Us, Outcome, Stats} = receive
        {Tag, Time, Result} ->
            S = case Mode of profilo -> stats(Pid); pura -> [] end,
            Pid ! {Tag, haltu},
            receive {'DOWN', Mon, process, Pid, normal} -> ok
            after 5000 -> exit(Pid, kill) end,
            {Time, Result, S};
        {'DOWN', Mon, process, Pid, Reason} ->
            {erlang:monotonic_time(microsecond) - TStart, {frua_eliro, Reason}, []}
    after Limit ->
        S = case Mode of profilo -> stats(Pid); pura -> [] end,
        exit(Pid, kill),
        receive {'DOWN', Mon, process, Pid, _} -> ok after 5000 -> ok end,
        {erlang:monotonic_time(microsecond) - TStart, tempolimo, S}
    end,
    io:format("STAGE52_TEST_RESULT mode=~p module=~p name=~p elapsed_us=~p result=~p~n",
              [Mode, M, F, Us, Outcome]),
    Sorted = lists:sublist(lists:sort(fun({_,_,_,_,A},{_,_,_,_,B}) -> A > B end, Stats), 40),
    lists:foreach(fun({Mod, Fn, Arity, Calls, TimeUs}) ->
        io:format("STAGE52_CALL_TIME test_module=~p test=~p module=~p function=~p arity=~p calls=~p time_us=~p~n",
                  [M, F, Mod, Fn, Arity, Calls, TimeUs])
    end, Sorted),
    {M, F, Us, Outcome, length(Stats)}.

run() ->
    Modules = test_modules(),
    Tests = test_functions(),
    true = length(Modules) =:= 54,
    true = length(Tests) =:= 621,
    io:format("STAGE52_PROFILE_START modules=~p tests=~p~n",
              [length(Modules), length(Tests)]),
    Clean = [measure(M, F, pura, 300000) || {M, F} <- Tests],
    TotalUs = lists:sum([Us || {_, _, Us, _, _} <- Clean]),
    MaxUs = lists:max([Us || {_, _, Us, _, _} <- Clean]),
    Failures = length([ok || {_, _, _, Outcome, _} <- Clean, Outcome =/= sukcesis]),
    io:format("STAGE52_PROFILE_PURE_SUM tests=~p total_us=~p max_us=~p failures=~p~n",
              [length(Clean), TotalUs, MaxUs, Failures]),
    case Failures of
        0 -> ok;
        _ -> erlang:error({testoj_malsukcesis, Failures})
    end,
    Top = lists:sublist(lists:sort(fun({_,_,A,_,_},{_,_,B,_,_}) -> A > B end, Clean), 5),
    lists:foreach(fun({M, F, Us, Outcome, _}) ->
        io:format("STAGE52_PROFILE_TOP module=~p name=~p elapsed_us=~p result=~p~n",
                  [M, F, Us, Outcome])
    end, Top),
    Profile = [begin
        install(),
        Result = measure(M, F, profilo, 300000),
        uninstall(),
        Result
    end || {M, F, _, _, _} <- Top],
    Count = lists:sum([N || {_, _, _, _, N} <- Profile]),
    io:format("STAGE52_PROFILE_END modules=~p tests=~p pure_total_us=~p max_us=~p profiled=~p stats=~p~n",
              [length(Modules), length(Tests), TotalUs, MaxUs, length(Profile), Count]),
    case Count > 0 andalso length(Profile) =:= 5 of
        true -> ok;
        false -> erlang:error(mankas_profilaj_datumoj)
    end.
