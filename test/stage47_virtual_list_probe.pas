program stage47_virtual_list_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils, BigInt, Stage46MonthLengthsDiscovery, Stage47VirtualLegacyList;

var Perfis, Pequenos, Grandes, Itens, Amostras, Invalidos, Rejeicoes, Pico: Integer;

procedure Exigir(Ok:Boolean; const Msg:string);
begin
  if not Ok then raise Exception.Create(Msg);
end;

function Iguais(const A,B:TComprimentosLegados):Boolean;
var I:Integer;
begin
  if Length(A)<>Length(B) then Exit(False);
  for I:=0 to High(A) do if A[I]<>B[I] then Exit(False);
  Result:=True;
end;

procedure Rejeitar(V:TVirtualLegacyList; const R:TBigInt);
var A:TComprimentosLegados; Recusou:Boolean;
begin
  A:=nil; Recusou:=False;
  try A:=V.ItemAt1(R);
  except on E:ERangeError do Recusou:=True end;
  Exigir(Recusou and (Length(A)=0),'Rank inválido não recusado.');
  Inc(Rejeicoes);
end;

procedure Emitir(V:TVirtualLegacyList; L,K:Integer; const R:TBigInt;
                 const Esperado:TComprimentosLegados; Pequeno:Boolean);
var A,B:TComprimentosLegados; I,Soma:Integer; Antes:string;
begin
  Antes:=BigToDecimal(R);
  A:=V.ItemAt1(R);
  B:=V.ItemAt1(R);
  Exigir(Iguais(A,B),'Consulta repetida divergiu.');
  Exigir(BigToDecimal(R)=Antes,'Rank de entrada alterado.');
  Exigir(Length(A)=K,'Quantidade de meses inválida.');
  Soma:=0;
  for I:=0 to High(A) do begin
    Exigir((A[I]>=4) and (A[I]<=123),'Comprimento inválido.');
    Inc(Soma,A[I]);
  end;
  Exigir(Soma=L,'Soma inválida.');
  if Pequeno then begin
    Exigir(Iguais(A,Esperado),'Diferença da lista histórica.');
    Inc(Itens);
  end else Inc(Amostras);
  Write('ITEM',#9,L,#9,K,#9,Antes,#9);
  for I:=0 to High(A) do begin
    if I>0 then Write(',');
    Write(A[I]);
  end;
  WriteLn;
  A[0]:=0;
  Exigir(Iguais(B,V.ItemAt1(R)),'Mutação de resultado contaminou consulta.');
end;

procedure Perfil(L,K:Integer);
var V:TVirtualLegacyList; N,Q,R,LimiteGrande,Copia:TBigInt;
    Lista:TListaComprimentosLegada; Alocadas,I:Integer; Pequeno,Recusou:Boolean;
begin
  Inc(Perfis);
  V:=TVirtualLegacyList.Create(L,K);
  try
    N:=V.Count;
    Exigir(BigCompare(N,ProvarCardinalidadeComprimentos(L,K))=0,'Contagem histórica divergente.');
    Exigir((V.CelulasDP>0) and (V.CelulasDP<=LIMITE_CELULAS_DP),'Limite DP.');
    if V.CelulasDP>Pico then Pico:=V.CelulasDP;
    Copia:=V.Count;
    Copia.Digits[0]:=0;
    Exigir(BigCompare(N,V.Count)=0,'Mutação de count contaminou DP.');
    Pequeno:=BigCompare(N,BigFromInt64(LIMITE_LISTA_ETAPA46))<=0;
    Lista:=nil; Alocadas:=-1; Recusou:=False;
    try Lista:=ListarTodosComprimentosLegados(L,K,Alocadas);
    except on E:EStage46LimiteLista do Recusou:=True end;
    if Pequeno then begin
      Inc(Pequenos);
      Exigir(not Recusou and (Length(Lista)=Alocadas) and
        (BigCompare(BigFromInt64(Alocadas),N)=0),'Lista histórica pequena divergente.');
    end else begin
      Inc(Grandes);
      Exigir(Recusou and (Alocadas=0) and (Length(Lista)=0),'Proteção histórica alterada.');
    end;
    WriteLn('PERFIL',#9,L,#9,K,#9,BigToDecimal(N),#9,V.CelulasDP,#9,Alocadas);
    if Pequeno then
      for I:=0 to High(Lista) do Emitir(V,L,K,BigFromInt64(I+1),Lista[I],True)
    else begin
      Emitir(V,L,K,BigOne,nil,False);
      BigDivModPositive(BigAddInt64(N,1),BigFromInt64(2),Q,R);
      Emitir(V,L,K,Q,nil,False);
      Emitir(V,L,K,N,nil,False);
      LimiteGrande:=BigFromDecimal('18446744073709551617');
      if BigCompare(N,LimiteGrande)>=0 then
        Emitir(V,L,K,LimiteGrande,nil,False);
    end;
    Rejeitar(V,BigZero);
    Rejeitar(V,BigFromInt64(-1));
    Rejeitar(V,BigAddInt64(N,1));
    Exigir(BigCompare(N,V.Count)=0,'Count alterado após consultas.');
    WriteLn('REJEICOES',#9,L,#9,K,#9,'3');
  finally V.Free end;
end;

procedure Invalido(L,K:Integer);
var V:TVirtualLegacyList; Recusou:Boolean;
begin
  V:=nil; Recusou:=False;
  try V:=TVirtualLegacyList.Create(L,K);
  except on E:ERangeError do Recusou:=True end;
  V.Free;
  Exigir(Recusou,'Perfil inválido aceite.');
  Inc(Invalidos);
  WriteLn('INVALIDO',#9,L,#9,K);
end;

var K,Hi:Integer;
begin
  for K:=3 to 47 do begin
    Hi:=123*K;
    if Hi>5778 then Hi:=5778;
    Perfil(252,K); Perfil(253,K); Perfil((252+Hi) div 2,K);
    Perfil(Hi-1,K); Perfil(Hi,K);
  end;
  Perfil(279,3); Perfil(280,3); Perfil(3000,47);
  Invalido(251,3); Invalido(5779,47); Invalido(5781,47);
  Invalido(252,2); Invalido(252,48); Invalido(370,3);
  Invalido(-1,3); Invalido(252,-1);
  Invalido(High(Integer),47); Invalido(252,High(Integer));
  Exigir((Perfis=228) and (Pequenos=90) and (Grandes=138) and
    (Itens=7047) and (Invalidos=10) and (Rejeicoes=684),'Matriz incompleta.');
  WriteLn('RESUMO',#9,Perfis,#9,Pequenos,#9,Grandes,#9,Itens,#9,
    Amostras,#9,Invalidos,#9,Rejeicoes,#9,Pico);
end.
