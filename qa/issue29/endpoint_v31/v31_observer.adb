with Ada.Command_Line;
with Ada.Text_IO;
with Ada.Streams;
with Ada.Streams.Stream_IO;
with Ada.Numerics.Big_Numbers.Big_Integers;
with Ada.Strings.Wide_Wide_Unbounded;
with Ada.Strings.UTF_Encoding.Wide_Wide_Strings;
with Normative_Oracle;
with Source_Language_Catalog;
procedure V31_Observer is
   use Ada.Numerics.Big_Numbers.Big_Integers;
   use Ada.Strings.Wide_Wide_Unbounded;
   use Ada.Strings.UTF_Encoding.Wide_Wide_Strings;
   use Ada.Command_Line;
   use Ada.Streams;
   F : Ada.Streams.Stream_IO.File_Type;
   procedure Emit (Tag : String; Name : Unbounded_Wide_Wide_String) is
      W : constant Wide_Wide_String := To_Wide_Wide_String (Name);
      S : constant String := Tag & Encode (W) & ASCII.LF;
      A : Stream_Element_Array (1 .. Stream_Element_Offset (S'Length));
   begin
      for I in S'Range loop
         A (Stream_Element_Offset (I - S'First + 1)) :=
           Stream_Element (Character'Pos (S (I)));
      end loop;
      Ada.Streams.Stream_IO.Write (F, A);
   end Emit;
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
   if not ((C = B (-15055671) and then T = B (-15057703))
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
      Ada.Text_IO.Put_Line ("V31 " & To_String (C) & " " & To_String (T) & " " &
         To_String (R.Year_Number) & Positive'Image (R.Cutlet_Canonical) &
         " " & To_String (R.Day_In_Cutlet) & Positive'Image (R.Month_Canonical) &
         " " & To_String (R.Day_In_Month));
      Ada.Streams.Stream_IO.Create (F, Ada.Streams.Stream_IO.Out_File, "names.raw");
      Emit ("CUTLET=", Source_Language_Catalog.Cutlet_Name (R.Cutlet_Canonical));
      Emit ("MONTH=", Source_Language_Catalog.Month_Name (R.Month_Canonical));
      Ada.Streams.Stream_IO.Close (F);
   end;
end V31_Observer;
