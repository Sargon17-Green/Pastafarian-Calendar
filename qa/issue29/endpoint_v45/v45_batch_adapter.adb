with Ada.Command_Line;
with Ada.Directories;
with Ada.Numerics.Big_Numbers.Big_Integers;
with Ada.Strings;
with Ada.Strings.Fixed;
with Normative_Oracle;
with V39_Wire;

-- Isolated QA transport draft. No production changes, no memoization.
-- Host must own an exclusive, empty working directory and supervise the process.
procedure V45_Batch_Adapter is
   use Ada.Command_Line;
   use Ada.Numerics.Big_Numbers.Big_Integers;
   use Ada.Directories;
   Max_Pairs : constant Positive := 8;
   type Pair is record
      C, T : Big_Integer := To_Big_Integer (0);
   end record;
   type Pair_Array is array (Positive range <>) of Pair;
   Inputs : Pair_Array (1 .. Max_Pairs);
   Root : constant String := Current_Directory;
   N : Natural;
   function Row_Name (I : Positive) return String is
     ("row-" & Ada.Strings.Fixed.Trim (Positive'Image (I), Ada.Strings.Both));
   function Parse_Bounded (S : String) return Big_Integer is
   begin
      if S'Length > 128 then
         raise Constraint_Error;
      end if;
      return V39_Wire.Parse (S);
   end Parse_Bounded;
begin
   if Argument_Count < 2 or else Argument_Count > 2 * Max_Pairs
     or else Argument_Count mod 2 /= 0
   then
      Set_Exit_Status (Failure);
      return;
   end if;
   N := Argument_Count / 2;
   -- Parse every request and reserve every output directory before the first F.
   for I in 1 .. N loop
      Inputs (I).C := Parse_Bounded (Argument (2 * I - 1));
      Inputs (I).T := Parse_Bounded (Argument (2 * I));
      if Exists (Compose (Root, Row_Name (I))) then
         raise Program_Error;
      end if;
   end loop;
   for I in 1 .. N loop
      Create_Directory (Compose (Root, Row_Name (I)));
   end loop;
   for I in 1 .. N loop
      Set_Directory (Compose (Root, Row_Name (I)));
      if Exists ("wire.raw") then
         raise Program_Error;
      end if;
      declare
         C : constant Big_Integer := Inputs (I).C;
         T : constant Big_Integer := Inputs (I).T;
         R : constant Normative_Oracle.Calendar_Result :=
           Normative_Oracle.Calendar_Date (C, T);
      begin
         V39_Wire.Emit (C, T, R.Year_Number, To_Big_Integer (R.Cutlet_Canonical),
                        R.Day_In_Cutlet, To_Big_Integer (R.Month_Canonical),
                        R.Day_In_Month);
      end;
      Set_Directory (Root);
   end loop;
   Set_Exit_Status (Success);
exception
   when others =>
      -- Preserve partial raw evidence. Host must reject the entire failed session.
      Set_Exit_Status (Failure);
end V45_Batch_Adapter;
