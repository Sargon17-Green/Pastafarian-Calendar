with Ada.Command_Line;
with Ada.Text_IO;
with Ada.Numerics.Big_Numbers.Big_Integers;
with Ada.Strings.Wide_Wide_Unbounded;
with Ada.Strings.UTF_Encoding.Wide_Wide_Strings;
with Normative_Oracle;
with Source_Language_Catalog;
procedure V29_Observer is
   use Ada.Numerics.Big_Numbers.Big_Integers;
   use Ada.Strings.Wide_Wide_Unbounded;
   use Ada.Strings.UTF_Encoding.Wide_Wide_Strings;
   use Ada.Command_Line;
   C, T : Big_Integer;
   function B (N : Integer) return Big_Integer is (To_Big_Integer (N));
begin
   if Argument_Count /= 2 then
      Ada.Text_IO.Put_Line ("REJECTED");
      Set_Exit_Status (Failure);
      return;
   end if;
   C := From_String (Argument (1));
   T := From_String (Argument (2));
   if not ((C = B (-15055671) and then T = B (-15055671))
      or else (C = B (-15055671) and then T = B (-15057703))
      or else (C = B (-15055671) and then T = B (-15053459))
      or else (C = B (-15055671) and then T = B (-15053458))
      or else (C = B (-15055672) and then T = B (-15055671))
      or else (C = B (-15055670) and then T = B (-15055671))
      or else (C = B (-15055629) and then T = B (-15055629)))
   then
      Ada.Text_IO.Put_Line ("REJECTED");
      Set_Exit_Status (Failure);
      return;
   end if;
   declare
      R : constant Normative_Oracle.Calendar_Result :=
        Normative_Oracle.Calendar_Date (C, T);
   begin
      Ada.Text_IO.Put_Line ("V29 " & To_String (C) & " " & To_String (T) & " " &
         To_String (R.Year_Number) & Positive'Image (R.Cutlet_Canonical) &
         " " & To_String (R.Day_In_Cutlet) & Positive'Image (R.Month_Canonical) &
         " " & To_String (R.Day_In_Month));
      Ada.Text_IO.Put_Line ("CUTLET=" & Encode (To_Wide_Wide_String
        (Source_Language_Catalog.Cutlet_Name (R.Cutlet_Canonical))));
      Ada.Text_IO.Put_Line ("MONTH=" & Encode (To_Wide_Wide_String
        (Source_Language_Catalog.Month_Name (R.Month_Canonical))));
   end;
end V29_Observer;
