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

procedure ConfirmarContagemRejeitada(const Nome:String; G,K:Integer);
var N:TBigInt;
begin
  try
    N:=ContarComposicoesLegadas(G,K);
  except
    on E:ERangeError do begin
      Writeln(ErrOutput,Nome,#9,'ERangeError');
      Exit;
    end;
  end;
  raise Exception.Create('A contagem aceitou dimensões inválidas: '+Nome);
end;

procedure ConfirmarSelecaoRejeitada(const Nome:String; Abertura,Fecho:Int64;
  K:Integer; const Posicao:TBigInt);
var Teste:TAnoSelecionado; PTeste:TComposicaoLegada;
begin
  Teste.Par.IndiceAbertura:=Abertura;
  Teste.Par.IndiceFecho:=Fecho;
  try
    PTeste:=EscolherComposicaoLegada(Teste,K,Posicao);
  except
    on E:ERangeError do begin
      Writeln(ErrOutput,Nome,#9,'ERangeError');
      Exit;
    end;
  end;
  raise Exception.Create('A seleção aceitou uma entrada inválida: '+Nome);
end;

procedure ConfirmarSelecaoAceite(const Nome:String; Abertura,Fecho:Int64;
  K:Integer; const Posicao:TBigInt);
var Teste:TAnoSelecionado; PTeste:TComposicaoLegada; J,Soma:Integer;
begin
  Teste.Par.IndiceAbertura:=Abertura;
  Teste.Par.IndiceFecho:=Fecho;
  PTeste:=EscolherComposicaoLegada(Teste,K,Posicao);
  if Length(PTeste)<>K then
    raise Exception.Create('Comprimento incorreto no controlo '+Nome);
  Soma:=0;
  for J:=0 to High(PTeste) do begin
    if PTeste[J]<=0 then
      raise Exception.Create('Parte não positiva no controlo '+Nome);
    Inc(Soma,PTeste[J]);
  end;
  if Soma<>(Fecho-Abertura) then
    raise Exception.Create('Soma incorreta no controlo '+Nome);
  Writeln(ErrOutput,Nome,#9,'ACEITE');
end;

procedure TestarRejeicoes;
var Total:Integer; N:TBigInt;
begin
  Total:=0;
  ConfirmarContagemRejeitada('COUNT_G_BELOW',5,6); Inc(Total);
  ConfirmarContagemRejeitada('COUNT_G_ABOVE',138,6); Inc(Total);
  ConfirmarContagemRejeitada('COUNT_K_BELOW',6,5); Inc(Total);
  ConfirmarContagemRejeitada('COUNT_K_ABOVE',6,18); Inc(Total);
  ConfirmarContagemRejeitada('COUNT_K_GT_G',6,7); Inc(Total);

  ConfirmarSelecaoRejeitada('SELECT_OPEN_BELOW',-4097,-4096,6,BigOne); Inc(Total);
  ConfirmarSelecaoRejeitada('SELECT_OPEN_ABOVE',4097,4096,6,BigOne); Inc(Total);
  ConfirmarSelecaoRejeitada('SELECT_CLOSE_BELOW',-4090,-4097,6,BigOne); Inc(Total);
  ConfirmarSelecaoRejeitada('SELECT_CLOSE_ABOVE',4090,4097,6,BigOne); Inc(Total);
  ConfirmarSelecaoRejeitada('SELECT_DELTA_BELOW',0,5,6,BigOne); Inc(Total);
  ConfirmarSelecaoRejeitada('SELECT_DELTA_ABOVE',0,138,6,BigOne); Inc(Total);
  ConfirmarSelecaoRejeitada('SELECT_K_BELOW',0,6,5,BigOne); Inc(Total);
  ConfirmarSelecaoRejeitada('SELECT_K_ABOVE',0,6,18,BigOne); Inc(Total);
  ConfirmarSelecaoRejeitada('SELECT_K_GT_G',0,6,7,BigOne); Inc(Total);
  ConfirmarSelecaoRejeitada('SELECT_RANK_NEGATIVE',0,6,6,BigFromInt64(-1)); Inc(Total);
  ConfirmarSelecaoRejeitada('SELECT_RANK_ZERO',0,6,6,BigZero); Inc(Total);
  N:=ContarComposicoesLegadas(137,17);
  ConfirmarSelecaoRejeitada('SELECT_RANK_ABOVE_MAX',0,137,17,BigAdd(N,BigOne)); Inc(Total);

  ConfirmarSelecaoAceite('BOUNDARY_MIN',-4096,-4090,6,BigOne);
  ConfirmarSelecaoAceite('BOUNDARY_MAX',4090,4096,6,BigOne);
  Writeln(ErrOutput,'NEGATIVE_CASES',#9,Total);
  Writeln(ErrOutput,'NEGATIVE_REJECTED',#9,Total);
  Writeln(ErrOutput,'NEGATIVE_UNEXPECTED',#9,0);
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
  TestarRejeicoes;
end.
