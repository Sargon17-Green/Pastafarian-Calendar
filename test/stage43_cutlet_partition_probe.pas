program stage43_cutlet_partition_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils, BigInt, Stage33YearSelection, Stage42CutletPartitionDiscovery, Stage43CutletPartitionPatch;
type TPortoesTeste=class(TSelecaoAnosPatch16)
  function Portao(K:Int64):TBigInt; override;
end;
function TPortoesTeste.Portao(K:Int64):TBigInt;
begin
  Result:=BigFromInt64(1000+42*K);
end;
var Fonte:TPortoesTeste; Ano:TAnoSelecionado; G,K,O,I,J:Integer; N,R,Dia:TBigInt; P:TComposicaoLegada;
procedure PrepararAno;
begin
  Ano.Par.IndiceAbertura:=-4; Ano.Par.IndiceFecho:=-4+G;
  Ano.Par.Abertura:=Fonte.Portao(Ano.Par.IndiceAbertura);
  Ano.Par.Fecho:=Fonte.Portao(Ano.Par.IndiceFecho);
end;
procedure Emitir(const Rank:TBigInt);
var J:Integer;
begin
  if O=0 then Dia:=BigAddInt64(Ano.Par.Abertura,1)
  else Dia:=Fonte.Portao(Ano.Par.IndiceAbertura+O);
  if DeslocamentoObrigatorio(Dia,Ano,Fonte)<>O then raise Exception.Create('Deslocamento incorreto.');
  P:=EscolherParticaoPatch21(Dia,Ano,K,Rank,Fonte);
  Write(G,#9,K,#9,O,#9,BigToDecimal(N),#9,BigToDecimal(Rank));
  for J:=0 to High(P) do Write(#9,P[J]);
  Writeln;
end;
procedure TestarLimites;
var A:TAnoSelecionado; X:TBigInt; P:TComposicaoLegada; I:Integer;
begin
  A:=Ano;
  if DeslocamentoObrigatorio(A.Par.Abertura,A,Fonte)<>0 then Halt(3);
  if DeslocamentoObrigatorio(A.Par.Fecho,A,Fonte)<>0 then Halt(4);
  if DeslocamentoObrigatorio(BigSubtractInt64(A.Par.Abertura,1),A,Fonte)<>0 then Halt(5);
  if DeslocamentoObrigatorio(BigAddInt64(A.Par.Fecho,1),A,Fonte)<>0 then Halt(6);
  Writeln(ErrOutput,'EXTREMOS_E_EXTERIORES',#9,4);
  for I:=1 to 8 do begin
    try
      case I of
        1:X:=ContarComposicoesFiltradas(5,6,0);
        2:X:=ContarComposicoesFiltradas(137,18,0);
        3:X:=ContarComposicoesFiltradas(6,6,6);
        4:X:=ContarComposicoesFiltradas(6,6,-1);
        5:P:=EscolherComposicaoFiltrada(A,17,1,BigZero);
        6:P:=EscolherComposicaoFiltrada(A,17,1,BigAdd(ContarComposicoesFiltradas(137,17,1),BigOne));
        7:O:=DeslocamentoObrigatorio(A.Par.Abertura,A,nil);
        8:begin A.Par.Fecho:=BigAddInt64(A.Par.Fecho,1); O:=DeslocamentoObrigatorio(A.Par.Abertura,A,Fonte); end;
      end;
    except
      on E:ERangeError do begin Writeln(ErrOutput,'REJEICAO',#9,I); Continue; end;
    end;
    raise Exception.Create('Entrada inválida aceite: '+IntToStr(I));
  end;
end;
begin
  Fonte:=TPortoesTeste.Create;
  try
    for G:=6 to 12 do begin
      PrepararAno;
      for K:=6 to G do for O:=0 to G-1 do begin
        N:=ContarComposicoesFiltradas(G,K,O);
        for I:=1 to BigToInt64Exact(N) do Emitir(BigFromInt64(I));
      end;
    end;
    G:=137; K:=17; PrepararAno;
    for J:=0 to 3 do begin
      case J of 0:O:=0; 1:O:=1; 2:O:=68; 3:O:=136; end;
      N:=ContarComposicoesFiltradas(G,K,O);
      Emitir(BigOne); R:=BigFloorDivPositive(N,BigFromInt64(2)); Emitir(R); Emitir(N);
    end;
    TestarLimites;
  finally Fonte.Free; end;
end.
