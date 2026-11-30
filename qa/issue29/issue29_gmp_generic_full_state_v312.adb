with Ada.Command_Line;
with Ada.Strings;
with Ada.Strings.Fixed;
with Ada.Text_IO;
with GNATCOLL.GMP.Integers;
with Canonical_Full_Weave_GMP_V164;

procedure Issue29_GMP_Generic_Full_State_V312 is
   package W renames Canonical_Full_Weave_GMP_V164;
   package G renames GNATCOLL.GMP.Integers;
   use Ada.Text_IO;
   use Ada.Strings.Fixed;
   use G;

   Tab : constant Character := Character'Val (9);

   function Clean (S : String) return String is
     (Trim (S, Ada.Strings.Both));

   function Field (S : String; Number : Positive) return String is
      Start   : Positive := S'First;
      Current : Positive := 1;
   begin
      for I in S'Range loop
         if S (I) = Tab then
            if Current = Number then
               if I = Start then
                  return "";
               end if;
               return S (Start .. I - 1);
            end if;
            Current := Current + 1;
            Start := I + 1;
         end if;
      end loop;
      if Current = Number then
         return S (Start .. S'Last);
      end if;
      raise Constraint_Error with "fixture field index out of range";
   end Field;

   function Field_Count (S : String) return Natural is
      Result : Natural := 1;
   begin
      for C of S loop
         if C = Tab then
            Result := Result + 1;
         end if;
      end loop;
      return Result;
   end Field_Count;

   function Parse_Lengths (S : String) return W.Natural_Array is
      Fields : Natural := 1;
   begin
      for C of S loop
         if C = ',' then
            Fields := Fields + 1;
         end if;
      end loop;
      declare
         Result : W.Natural_Array (1 .. Fields);
         Start  : Positive := S'First;
      begin
         for J in Result'Range loop
            declare
               Comma : Natural := 0;
               Stop  : Natural;
            begin
               for I in Start .. S'Last loop
                  if S (I) = ',' then
                     Comma := I;
                     exit;
                  end if;
               end loop;
               if Comma = 0 then
                  Stop := S'Last;
               else
                  Stop := Comma - 1;
               end if;
               Result (J) := Natural'Value (Clean (S (Start .. Stop)));
               if Comma /= 0 then
                  Start := Comma + 1;
               end if;
            end;
         end loop;
         return Result;
      end;
   end Parse_Lengths;

   function Number_Image (N : Natural) return String is
     (Trim (Natural'Image (N), Ada.Strings.Both));

   procedure Check_Word
     (F : W.Family; Rank_Text, Expected_Word : String)
   is
      Actual : constant W.Natural_Array := W.Unrank (F, G.Make (Rank_Text));
   begin
      if Actual'Length /= Expected_Word'Length then
         raise Program_Error with "generic full-state unrank length mismatch";
      end if;
      for I in Actual'Range loop
         declare
            P : constant Positive := Expected_Word'First + I - Actual'First;
            Expected : constant Natural :=
              Natural'Value (Expected_Word (P .. P));
         begin
            if Actual (I) /= Expected then
               raise Program_Error with
                 "generic full-state unrank mismatch at position" & Number_Image (I);
            end if;
         end;
      end loop;
   end Check_Word;

   procedure Expect_Rejected (F : W.Family; Rank : G.Big_Integer) is
      Rejected : Boolean := False;
   begin
      begin
         declare
            Ignore : constant W.Natural_Array := W.Unrank (F, Rank);
         begin
            if Ignore'Length = 0 then
               raise Program_Error with "unexpected empty unrank result";
            end if;
         end;
      exception
         when Constraint_Error =>
            Rejected := True;
      end;
      if not Rejected then
         raise Program_Error with "generic full-state accepted out-of-range rank";
      end if;
   end Expect_Rejected;

   Input : File_Type;
   Line  : String (1 .. 4096);
   Last  : Natural;
   Rows  : Natural := 0;
   Rank_Checks : Natural := 0;
   Position_Checks : Natural := 0;

begin
   if Ada.Command_Line.Argument_Count /= 1 then
      raise Constraint_Error with "expected families.tsv path";
   end if;

   Open (Input, In_File, Ada.Command_Line.Argument (1));
   while not End_Of_File (Input) loop
      Get_Line (Input, Line, Last);
      if Last > 0 then
         declare
            S : constant String := Line (1 .. Last);
         begin
            if Field_Count (S) /= 8 then
               raise Program_Error with "generic fixture row must have eight fields";
            end if;

            declare
               Lengths : constant W.Natural_Array := Parse_Lengths (Field (S, 1));
               Expected_Count : constant String := Field (S, 2);
               F : W.Family (Lengths'Length);
               Count_Value : G.Big_Integer;
               Upper : G.Big_Integer := G.Make (Expected_Count);
               Total_Days : Natural := 0;
            begin
               if Lengths'Length < 1 or else Lengths'Length > 5 then
                  raise Program_Error with "generic fixture month count outside 1..5";
               end if;

               W.Build (F, Lengths);
               W.Count (F, Count_Value);
               if Count_Value /= G.Make (Expected_Count) then
                  raise Program_Error with "Ada GMP count differs from generic full-state DP";
               end if;

               Check_Word (F, Field (S, 3), Field (S, 4));
               Check_Word (F, Field (S, 5), Field (S, 6));
               Check_Word (F, Field (S, 7), Field (S, 8));
               Rank_Checks := Rank_Checks + 3;

               Expect_Rejected (F, G.Make ("0"));
               G.Add (Upper, G.Make ("1"));
               Expect_Rejected (F, Upper);

               for N of Lengths loop
                  Total_Days := Total_Days + N;
               end loop;
               Position_Checks := Position_Checks + 3 * Total_Days;
               Rows := Rows + 1;
            end;
         end;
      end if;
   end loop;
   Close (Input);

   if Rows /= 41 or else Rank_Checks /= 123
     or else Position_Checks /= 1_464
   then
      raise Program_Error with "generic full-state fixture coverage totals mismatch";
   end if;

   Put_Line
     ("ADA_GMP_GENERIC_FULL_STATE_PASS families=" & Number_Image (Rows)
      & " ranks=" & Number_Image (Rank_Checks)
      & " positions=" & Number_Image (Position_Checks));
end Issue29_GMP_Generic_Full_State_V312;
