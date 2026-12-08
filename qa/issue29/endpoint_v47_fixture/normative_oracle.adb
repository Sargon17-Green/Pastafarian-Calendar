with Ada.Text_IO;
package body Normative_Oracle is
   use BI;
   function Calendar_Date (C, T : Big_Integer) return Calendar_Result is
      F : Ada.Text_IO.File_Type;
      function Result (Y, K, D, M, MD : Integer) return Calendar_Result is
        (To_Big_Integer (Y), K, To_Big_Integer (D), M, To_Big_Integer (MD));
   begin
      -- Frozen four-row replay fixture ONLY; no actual calendar calculation.
      Ada.Text_IO.Create (F, Ada.Text_IO.Out_File, "fixture-entry");
      Ada.Text_IO.Put_Line (F, "SYNTHETIC_ONLY");
      Ada.Text_IO.Close (F);
      if C = To_Big_Integer (-15055671) then
         if T = To_Big_Integer (-15055671) then return Result (5000,10,503,20,56);
         elsif T = To_Big_Integer (-15053459) then return Result (5000,13,218,26,105);
         elsif T = To_Big_Integer (-15053458) then return Result (5001,9,1,41,1);
         end if;
      elsif C = To_Big_Integer (-15055672) and then T = To_Big_Integer (-15055671) then
         return Result (5000,9,503,36,6);
      end if;
      raise Constraint_Error;
   end Calendar_Date;
end Normative_Oracle;
