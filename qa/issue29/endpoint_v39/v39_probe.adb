with Ada.Command_Line;
with V39_Wire;
procedure V39_Probe is
   use Ada.Command_Line;
   use V39_Wire;
begin
   if Argument_Count /= 7 then
      Set_Exit_Status (Failure);
      return;
   end if;
   Emit (Parse (Argument (1)), Parse (Argument (2)), Parse (Argument (3)),
         Parse (Argument (4)), Parse (Argument (5)), Parse (Argument (6)),
         Parse (Argument (7)));
exception
   when Constraint_Error =>
      Set_Exit_Status (Failure);
end V39_Probe;
