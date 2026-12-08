program stage42_cutlet_partition_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils, BigInt, Stage33YearSelection, Stage42CutletPartitionDiscovery;
var Ano:TAnoSelecionado; G,K,I:Integer; R,N:TBigInt; P:TComposicaoLegada;
procedure Emitir(const Posicao:TBigInt);
var J:Integer;
begin
  P:=EscolherComposicaoLegada(Ano,K,Posicao);
  Write(G,#9,K,#9,BigToDecimal(N),#9,BigToDecimal(Posicao));
  for J:=0 to High(P) do Write(#9,P[J]);
  Writeln;
end;
begin
  Ano.Par.IndiceAbertura:=-4;
  for G:=6 to 12 do begin
    Ano.Par.IndiceFecho:=-4+G;
    for K:=6 to G do begin
      N:=ContarComposicoesLegadas(G,K);
      for I:=1 to BigToInt64Exact(N) do Emitir(BigFromInt64(I));
    end;
  end;
  G:=137; K:=17; Ano.Par.IndiceFecho:=-4+G;
  N:=ContarComposicoesLegadas(G,K);
  Emitir(BigOne); Emitir(N);
end.
