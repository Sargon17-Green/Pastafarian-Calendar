with GNATCOLL.GMP.Integers;
procedure V44_GMP_Smoke is
   package G renames GNATCOLL.GMP.Integers;
   A : G.Big_Integer := G.Make ("12345678901234567890");
   B : G.Big_Integer := G.Make ("98765432109876543210");
   C : G.Big_Integer := G.Make ("0");
   Expected : constant G.Big_Integer :=
     G.Make ("1219326311370217952237463801111263526900");
begin
   G.Set (C, A);
   G.Multiply (C, B);
   if C /= Expected then
      raise Program_Error with "GMP multiplication mismatch";
   end if;
end V44_GMP_Smoke;
