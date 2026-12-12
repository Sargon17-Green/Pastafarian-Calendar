unit Etapa55Perfis;
{$MODE OBJFPC}{$H+}{$CODEPAGE UTF8}

interface

procedure ObterPerfil(out I,C,T:Integer);

implementation

uses SysUtils;

procedure ObterPerfil(out I,C,T:Integer);
const
  F=-15055671;
  Calculos:array[1..7] of Integer=(F,F,F,F+1,F-1,F-17,F+3);
  Alvos:array[1..7] of Integer=(F,F-2032,F+2213,F-1,F+1,-15061829,F);
begin
  if ParamCount<>1 then raise Exception.Create('Indicar o número do perfil.');
  I:=StrToInt(ParamStr(1));
  if (I<1) or (I>7) then raise ERangeError.Create('Perfil fora do domínio.');
  C:=Calculos[I]; T:=Alvos[I];
end;

end.
