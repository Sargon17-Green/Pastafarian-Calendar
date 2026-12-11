-module(stage52_module_runner).
-export([run/0]).

profiled_modules() ->
    [
        'pastafari@calendar',
        'pastafari@calendar_sauce',
        'pastafari@month_weave_suffix',
        'pastafari@core',
        'pastafari@gregorian',
        'reference@calendar',
        'reference@sauce',
        'reference@core'
    ].

install_traces(Modules) ->
    lists:foreach(
        fun(Module) ->
            case code:ensure_loaded(Module) of
                {module, Module} ->
                    Matched = erlang:trace_pattern(
                        {Module, '_', '_'},
                        true,
                        [local, call_time]
                    ),
                    io:format("STAGE52_TRACE_INSTALL module=~p matched=~p~n", [Module, Matched]);
                Error ->
                    io:format("STAGE52_TRACE_LOAD_ERROR module=~p error=~p~n", [Module, Error])
            end
        end,
        Modules
    ).

test_functions() ->
    lists:sort(
        fun({FunctionA, _}, {FunctionB, _}) -> FunctionA < FunctionB end,
        [
            {Function, Arity}
         || {Function, Arity} <- pastafari_date_converter_test:module_info(exports),
            Arity =:= 0,
            lists:suffix("_test", atom_to_list(Function))
        ]
    ).

run_one_test({Function, 0}) ->
    {Elapsed, Outcome} = timer:tc(
        fun() ->
            try apply(pastafari_date_converter_test, Function, []) of
                _ -> pass
            catch
                Class:Reason:Stack -> {fail, Class, Reason, Stack}
            end
        end
    ),
    io:format(
        "STAGE52_TEST_RESULT name=~p elapsed_ms=~p result=~p~n",
        [Function, Elapsed div 1000, case Outcome of pass -> pass; _ -> fail end]
    ),
    {Function, Elapsed, Outcome}.

collect_stats(Modules) ->
    lists:flatmap(
        fun(Module) ->
            case code:ensure_loaded(Module) of
                {module, Module} ->
                    lists:filtermap(
                        fun({Function, Arity}) ->
                            case erlang:trace_info({Module, Function, Arity}, call_time) of
                                {call_time, {Calls, Time}} when Calls > 0 ->
                                    {true, {Module, Function, Arity, Calls, Time}};
                                _ ->
                                    false
                            end
                        end,
                        Module:module_info(functions)
                    );
                _ ->
                    []
            end
        end,
        Modules
    ).

run() ->
    Modules = profiled_modules(),
    install_traces(Modules),
    Tests = test_functions(),
    {WallElapsed, Results} = timer:tc(fun() -> lists:map(fun run_one_test/1, Tests) end),
    Stats = collect_stats(Modules),
    TopStats = lists:sublist(
        lists:sort(
            fun({_, _, _, _, TimeA}, {_, _, _, _, TimeB}) -> TimeA > TimeB end,
            Stats
        ),
        60
    ),
    Failed = [Result || Result = {_, _, Outcome} <- Results, Outcome =/= pass],
    TotalTestElapsed = lists:sum([Elapsed || {_, Elapsed, _} <- Results]),
    io:format(
        "STAGE52_PROFILE_SUMMARY tests=~p failed=~p wall_ms=~p test_sum_ms=~p~n",
        [length(Tests), length(Failed), WallElapsed div 1000, TotalTestElapsed div 1000]
    ),
    lists:foreach(
        fun({Module, Function, Arity, Calls, Time}) ->
            io:format(
                "STAGE52_CALL_TIME module=~p function=~p arity=~p calls=~p time_ms=~p time_us=~p~n",
                [Module, Function, Arity, Calls, Time div 1000, Time]
            )
        end,
        TopStats
    ),
    lists:foreach(
        fun(Module) ->
            erlang:trace_pattern({Module, '_', '_'}, false, [local, call_time])
        end,
        Modules
    ),
    timer:sleep(1000),
    case Failed of
        [] -> erlang:halt(0);
        _ -> erlang:halt(1)
    end.
