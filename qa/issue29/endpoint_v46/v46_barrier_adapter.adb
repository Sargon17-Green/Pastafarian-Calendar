with Ada.Command_Line;
with Ada.Directories;
with Ada.Numerics.Big_Numbers.Big_Integers;
with Ada.Strings;
with Ada.Strings.Fixed;
with Normative_Oracle;
with V39_Wire;
with GNAT.OS_Lib;

-- Isolated QA transport draft. No production changes, no memoization.
-- Host must own an exclusive, empty working directory and supervise the process.
procedure V46_Barrier_Adapter is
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
   Nonce : String (1 .. 32);
   function Frame (Kind : String; I : Natural) return String is
     (Kind & " " & Nonce & " " &
      Ada.Strings.Fixed.Trim (Natural'Image (I), Ada.Strings.Both) & ASCII.LF);
   procedure Expect (Kind : String; I : Natural) is
      Wanted : constant String := Frame (Kind, I);
      Ch : aliased Character;
   begin
      -- Byte-exact framing: EOF, partial line, stale sequence or wrong nonce fails closed.
      for J in Wanted'Range loop
         if GNAT.OS_Lib.Read (GNAT.OS_Lib.Standin, Ch'Address, 1) /= 1
           or else Ch /= Wanted (J)
         then
            raise Program_Error;
         end if;
      end loop;
   end Expect;
   procedure Signal_Row (Kind : String; I : Natural) is
      Msg : aliased constant String := Frame (Kind, I);
   begin
      if GNAT.OS_Lib.Write (GNAT.OS_Lib.Standout, Msg'Address, Msg'Length) /= Msg'Length then
         raise Program_Error;
      end if;
   end Signal_Row;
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
   if Argument_Count < 3 or else Argument_Count > 1 + 2 * Max_Pairs
     or else Argument_Count mod 2 /= 1
   then
      Set_Exit_Status (Failure);
      return;
   end if;
   if Argument (1)'Length /= Nonce'Length then
      raise Constraint_Error;
   end if;
   Nonce := Argument (1);
   for Ch of Nonce loop
      if Ch not in '0' .. '9' and then Ch not in 'a' .. 'f' then
         raise Constraint_Error;
      end if;
   end loop;
   N := (Argument_Count - 1) / 2;
   -- Parse every request and check every planned path before the first F.
   for I in 1 .. N loop
      Inputs (I).C := Parse_Bounded (Argument (2 * I));
      Inputs (I).T := Parse_Bounded (Argument (2 * I + 1));
      if Exists (Compose (Root, Row_Name (I))) then
         raise Program_Error;
      end if;
   end loop;
   Expect ("GO", 0);
   for I in 1 .. N loop
      Create_Directory (Compose (Root, Row_Name (I)));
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
      Signal_Row ("READY", I);
      Expect ("ACK", I);
   end loop;
   Signal_Row ("DONE", N);
   Set_Exit_Status (Success);
exception
   when others =>
      -- Preserve partial raw evidence. Host must reject the entire failed session.
      Set_Exit_Status (Failure);
end V46_Barrier_Adapter;
