with GNATCOLL.GMP.Integers;
procedure V44_GMP_Smoke is
   package G renames GNATCOLL.GMP.Integers;
   use G;
   A : Big_Integer := Make ("12345678901234567890");
   B : Big_Integer := Make ("98765432109876543210");
   C : Big_Integer := Make ("0");
   Expected : constant Big_Integer :=
     Make ("1219326311370217952237463801111263526900");
begin
   Set (C, A);
   Multiply (C, B);
   if C /= Expected then
      raise Program_Error with "GMP multiplication mismatch";
   end if;
end V44_GMP_Smoke;
