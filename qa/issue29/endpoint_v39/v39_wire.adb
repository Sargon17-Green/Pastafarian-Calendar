with Ada.Streams;
with Ada.Streams.Stream_IO;
with Ada.Strings;
with Ada.Strings.Fixed;
with Ada.Strings.Wide_Wide_Unbounded;
with Ada.Strings.UTF_Encoding.Wide_Wide_Strings;
with Source_Language_Catalog;
package body V39_Wire is
   use BI;
   use Ada.Streams;
   use Ada.Strings.Wide_Wide_Unbounded;
   use Ada.Strings.UTF_Encoding.Wide_Wide_Strings;
   function Decimal (V : Big_Integer) return String is
     (Ada.Strings.Fixed.Trim (To_String (V), Ada.Strings.Both));
   function Parse (S : String) return Big_Integer is
      I : Integer := S'First;
   begin
      if S'Length = 0 then
         raise Constraint_Error;
      end if;
      if S (I) = '-' then
         I := I + 1;
      end if;
      if I > S'Last or else (S (I) = '0' and then (I /= S'Last or else I /= S'First)) then
         raise Constraint_Error;
      end if;
      for J in I .. S'Last loop
         if S (J) not in '0' .. '9' then
            raise Constraint_Error;
         end if;
      end loop;
      declare
         V : constant Big_Integer := From_String (S);
      begin
         if Decimal (V) /= S then
            raise Constraint_Error;
         end if;
         return V;
      end;
   end Parse;
   procedure Emit (C, T, Y, Cutlet, Cutlet_Day, Month, Month_Day : Big_Integer) is
      F : Ada.Streams.Stream_IO.File_Type;
      procedure Line (S : String) is
         B : constant String := S & ASCII.LF;
         A : Stream_Element_Array (1 .. Stream_Element_Offset (B'Length));
      begin
         for I in B'Range loop
            A (Stream_Element_Offset (I - B'First + 1)) :=
              Stream_Element (Character'Pos (B (I)));
         end loop;
         Ada.Streams.Stream_IO.Write (F, A);
      end Line;
   begin
      if Cutlet < To_Big_Integer (1) or else Cutlet > To_Big_Integer (17)
        or else Month < To_Big_Integer (1) or else Month > To_Big_Integer (47)
        or else Cutlet_Day < To_Big_Integer (1) or else Month_Day < To_Big_Integer (1)
      then
         raise Constraint_Error;
      end if;
      declare
         CN : constant String := Encode (To_Wide_Wide_String
           (Source_Language_Catalog.Cutlet_Name (To_Integer (Cutlet))));
         MN : constant String := Encode (To_Wide_Wide_String
           (Source_Language_Catalog.Month_Name (To_Integer (Month))));
      begin
         Ada.Streams.Stream_IO.Create (F, Ada.Streams.Stream_IO.Out_File, "wire.raw");
         Line ("V39");
         Line ("C=" & Decimal (C));
         Line ("T=" & Decimal (T));
         Line ("YEAR=" & Decimal (Y));
         Line ("CUTLET_INDEX=" & Decimal (Cutlet));
         Line ("DAY_IN_CUTLET=" & Decimal (Cutlet_Day));
         Line ("MONTH_INDEX=" & Decimal (Month));
         Line ("DAY_IN_MONTH=" & Decimal (Month_Day));
         Line ("CUTLET=" & CN);
         Line ("MONTH=" & MN);
         Ada.Streams.Stream_IO.Close (F);
      end;
   end Emit;
end V39_Wire;
