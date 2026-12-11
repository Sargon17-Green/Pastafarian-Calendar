-module(stage52_profile_v2).
-export([run/0]).

modules() ->
    ['pastafari@calendar', 'pastafari@calendar_sauce',
     'pastafari@month_weave_suffix', 'reference@calendar',
     'reference@sauce', 'reference@core'].

tests() ->
    {module, pastafari_date_converter_test} = code:ensure_loaded(pastafari_date_converter_test),
    lists:sort([F || {F, 0} <- pastafari_date_converter_test:module_info(exports),
                    lists:suffix("_test", atom_to_list(F))]).

install() ->
    lists:foreach(fun(M) ->
        {module, M} = code:ensure_loaded(M),
        N = erlang:trace_pattern({M, '_', '_'}, true, [call_time]),
        true = N > 0,
        io:format("STAGE52_TRACE_INSTALL module=~p matched=~p~n", [M, N])
    end, modules()).

uninstall() ->
    lists:foreach(fun(M) ->
        erlang:trace_pattern({M, '_', '_'}, false, [call_time])
    end, modules()).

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
    end, modules()).

measure(F, Mode, Limit) ->
    Parent = self(),
    Tag = make_ref(),
    {Pid, Mon} = spawn_monitor(fun() ->
        case Mode of profilo -> 1 = erlang:trace(self(), true, [call]); pura -> ok end,
        T0 = erlang:monotonic_time(microsecond),
        Outcome = try apply(pastafari_date_converter_test, F, []) of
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
    io:format("STAGE52_TEST_RESULT mode=~p name=~p elapsed_us=~p result=~p~n",
              [Mode, F, Us, Outcome]),
    Sorted = lists:sublist(lists:sort(fun({_,_,_,_,A},{_,_,_,_,B}) -> A > B end, Stats), 40),
    lists:foreach(fun({M, Fn, Arity, Calls, TimeUs}) ->
        io:format("STAGE52_CALL_TIME test=~p module=~p function=~p arity=~p calls=~p time_us=~p~n",
                  [F, M, Fn, Arity, Calls, TimeUs])
    end, Sorted),
    {F, Us, Outcome, length(Stats)}.

run() ->
    Tests = tests(),
    true = length(Tests) > 0,
    true = lists:member(calendar_modern_self_date_test, Tests),
    io:format("STAGE52_PROFILE_START tests=~p~n", [length(Tests)]),
    Clean = [measure(F, pura, 90000) || F <- Tests],
    Top = lists:sublist(lists:sort(fun({_,A,_,_},{_,B,_,_}) -> A > B end, Clean), 3),
    Profile = [begin
        install(),
        Result = measure(F, profilo, 120000),
        uninstall(),
        Result
    end || {F,_,_,_} <- Top],
    Count = lists:sum([N || {_,_,_,N} <- Profile]),
    io:format("STAGE52_PROFILE_END pure=~p profiled=~p stats=~p~n",
              [length(Clean), length(Profile), Count]),
    case Count > 0 andalso length(Profile) =:= 3 of
        true -> ok;
        false -> erlang:error(mankas_profilaj_datumoj)
    end.
