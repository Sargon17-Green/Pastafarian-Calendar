-module(stage52_shared_stones_qa).
-export([run/0]).

gap(I) ->
    Foundation = -15055671,
    P = 'pastafari@calendar_sauce':sauce(Foundation, Foundation + I),
    R = 'reference@sauce':sauce(Foundation, Foundation + I),
    P = R,
    PS = 'pastafari@calendar_sauce':ask_bowl(P, 1, 1),
    RS = 'reference@sauce':ask_bowl(R, 1, 1),
    PS = RS,
    PR = 'pastafari@calendar_sauce':choose_rank(PS, 922),
    RR = 'reference@sauce':choose_rank(RS, 922),
    PR = RR,
    G = 41 + PR,
    true = G >= 42 andalso G =< 963,
    G.

kontrolu_pordegojn() ->
    Indeksoj = lists:seq(-256, -1) ++ lists:seq(1, 256)
        ++ [-31488, -31487, -10000, -1000, 1000, 10000, 31487, 31488],
    lists:foreach(fun(I) -> _ = gap(I) end, Indeksoj),
    P0 = 'pastafari@calendar':new_gate_state(),
    P1 = 'pastafari@calendar':ensure_gate_index(P0, -256),
    P2 = 'pastafari@calendar':ensure_gate_index(P1, 256),
    R0 = 'reference@calendar':new_gate_state(),
    R1 = 'reference@calendar':ensure_gate_index(R0, -256),
    R2 = 'reference@calendar':ensure_gate_index(R1, 256),
    lists:foreach(fun(I) ->
        V = 'pastafari@calendar':gate_value(P2, I),
        V = 'reference@calendar':gate_value(R2, I)
    end, lists:seq(-256, 256)),
    io:format("PORD_EGALAJ=~p KUMULAJ_EGALAJ=513~n", [length(Indeksoj)]).

mezuru(F) ->
    T0 = erlang:monotonic_time(microsecond),
    _ = apply(pastafari_date_converter_test, F, []),
    Us = erlang:monotonic_time(microsecond) - T0,
    io:format("PURA_TEMPO testo=~p mikrosekundoj=~p SUKCESO~n", [F, Us]).

run() ->
    kontrolu_pordegojn(),
    mezuru(calendar_modern_self_date_test),
    mezuru(calendar_fixed_target_vary_calculation_test),
    mezuru(calendar_negative_day_inputs_test),
    io:format("QA_FINO SUKCESO~n"),
    nil.
