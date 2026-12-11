program stage46_month_lengths_probe;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}
uses SysUtils, BigInt, Stage46MonthLengthsDiscovery;

var Perfis,Materializados,Recusados,Linhas,Invalidos:Integer;

procedure Perfil(L,K:Integer);
var Total,Bytes:TBigInt; Lista:TListaComprimentosLegada;
    Alocadas,I,J:Integer; Estado:string;
begin
  Inc(Perfis);
  Total:=ProvarCardinalidadeComprimentos(L,K);
  Bytes:=ProvarBytesMinimosComprimentos(L,K,Total);
  Alocadas:=-1;
  Lista:=nil;
  try
    Lista:=ListarTodosComprimentosLegados(L,K,Alocadas);
    Estado:='MATERIALIZADA';
    if (Alocadas<>Length(Lista)) or
       (BigCompare(BigFromInt64(Alocadas),Total)<>0) or
       (Alocadas>LIMITE_LISTA_ETAPA46) then
      raise Exception.Create('Contagem da lista não coincide.');
    Inc(Materializados);
    Inc(Linhas,Alocadas);
  except
    on E:EStage46LimiteLista do begin
      Estado:='RECUSADA';
      if (Alocadas<>0) or (Length(Lista)<>0) then
        raise Exception.Create('Recusa depois de alocar linhas.');
      Inc(Recusados);
    end;
  end;
  WriteLn('PERFIL',#9,L,#9,K,#9,BigToDecimal(Total),#9,BigToDecimal(Bytes),#9,Estado,#9,Alocadas);
  for I:=0 to High(Lista) do begin
    Write('ITEM',#9,L,#9,K,#9,I+1,#9);
    for J:=0 to High(Lista[I]) do begin
      if J>0 then Write(',');
      Write(Lista[I][J]);
    end;
    WriteLn;
  end;
end;

procedure Invalido(L,K:Integer);
var C:TBigInt; Lista:TListaComprimentosLegada;
    Alocadas:Integer; ContagemRecusada,ListaRecusada:Boolean;
begin
  ContagemRecusada:=False;
  ListaRecusada:=False;
  Alocadas:=-1;
  Lista:=nil;
  try C:=ProvarCardinalidadeComprimentos(L,K);
  except on E:ERangeError do ContagemRecusada:=True end;
  try Lista:=ListarTodosComprimentosLegados(L,K,Alocadas);
  except on E:ERangeError do ListaRecusada:=True end;
  if not ContagemRecusada or not ListaRecusada or (Alocadas<>0) or (Length(Lista)<>0) then
    raise Exception.Create('Entrada inválida não foi recusada antes de alocar.');
  Inc(Invalidos);
  WriteLn('INVALIDO',#9,L,#9,K,#9,'CONTAGEM_RECUSADA',#9,'LISTA_RECUSADA',#9,Alocadas);
end;

var K,Lo,Hi:Integer;
begin
  if SizeOf(Integer)<>4 then raise Exception.Create('Tamanho de célula diferente de 4 bytes.');
  Perfis:=0; Materializados:=0; Recusados:=0; Linhas:=0; Invalidos:=0;
  for K:=3 to 47 do begin
    Lo:=252;
    if 4*K>Lo then Lo:=4*K;
    Hi:=123*K;
    if Hi>5778 then Hi:=5778;
    Perfil(Lo,K); Perfil(Lo+1,K); Perfil((Lo+Hi) div 2,K);
    Perfil(Hi-1,K); Perfil(Hi,K);
  end;
  Perfil(279,3); Perfil(280,3); Perfil(3000,47);
  Invalido(251,3); Invalido(5779,47); Invalido(5781,47);
  Invalido(252,2); Invalido(252,48); Invalido(370,3);
  Invalido(-1,3); Invalido(252,-1);
  Invalido(High(Integer),47); Invalido(252,High(Integer));
  if (Perfis<>228) or (Materializados<>90) or (Recusados<>138) or
     (Linhas<>7047) or (Invalidos<>10) then
    raise Exception.Create('Matriz incompleta ou divergente.');
  WriteLn('RESUMO',#9,Perfis,#9,Materializados,#9,Recusados,#9,Linhas,#9,Invalidos);
end.
