with Ada.Command_Line;
with Ada.Directories;
with Ada.Numerics.Big_Numbers.Big_Integers;
with Normative_Oracle;
with V39_Wire;

-- QA candidate transport only. Never invoked by V40.
procedure V40_Adapter is
   use Ada.Command_Line;
   use Ada.Numerics.Big_Numbers.Big_Integers;
begin
   -- Reject stale output before parsing or any calendar call.
   if Argument_Count /= 2 or else Ada.Directories.Exists ("wire.raw") then
      Set_Exit_Status (Failure);
      return;
   end if;
   declare
      C : constant Big_Integer := V39_Wire.Parse (Argument (1));
      T : constant Big_Integer := V39_Wire.Parse (Argument (2));
      R : constant Normative_Oracle.Calendar_Result :=
        Normative_Oracle.Calendar_Date (C, T);
   begin
      V39_Wire.Emit (C, T, R.Year_Number, To_Big_Integer (R.Cutlet_Canonical),
                     R.Day_In_Cutlet, To_Big_Integer (R.Month_Canonical),
                     R.Day_In_Month);
   end;
exception
   when others =>
      Set_Exit_Status (Failure);
end V40_Adapter;
