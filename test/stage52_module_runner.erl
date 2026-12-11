-module(stage52_module_runner).
-export([run/0]).

run() ->
    {Elapsed, Result} =
        timer:tc(fun() -> eunit:test([pastafari_date_converter_test], [verbose]) end),
    io:format(
        "STAGE52_MODULE_RESULT module=pastafari_date_converter_test elapsed_ms=~p result=~p~n",
        [Elapsed div 1000, Result]
    ),
    case Result of
        ok -> erlang:halt(0);
        _ -> erlang:halt(1)
    end.
