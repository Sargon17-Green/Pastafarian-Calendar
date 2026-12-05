program Stage32FNV64WrapProbe;

{$IFDEF FPC}
{$MODE OBJFPC}{$H+}
{$ENDIF}

uses
  SysUtils;

function Hex64(Value: QWord): string;
const
  Digits = '0123456789ABCDEF';
var
  I: Integer;
  Nibble: QWord;
begin
  Result := '';
  for I := 15 downto 0 do
  begin
    Nibble := (Value shr (I * 4)) and QWord($F);
    Result := Result + Digits[Integer(Nibble) + 1];
  end;
end;

var
  Hash: QWord;

begin
  Hash := QWord($CBF29CE484222325);
  Hash := Hash xor QWord(Ord('0'));
  Hash := Hash * QWord(1099511628211);
  Writeln('FNV64_FIRST_STEP|', Hex64(Hash));
end.
