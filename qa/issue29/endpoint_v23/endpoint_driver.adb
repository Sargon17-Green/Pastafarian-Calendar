with Ada.Command_Line;
with Ada.Text_IO;
with Endpoint_Weave_V16;
with GNATCOLL.GMP;

procedure Endpoint_Driver is
   use Ada.Text_IO;
   use Endpoint_Weave_V16;
   use G;
   function Parse (S : String) return Natural_Array is
      N : Natural := 1;
      Start : Positive := S'First;
   begin
      if S'Length = 0 then raise Constraint_Error; end if;
      for Ch of S loop if Ch = ',' then N := N+1; end if; end loop;
      declare
         A : Natural_Array (1 .. N);
         I : Positive := 1;
      begin
         for J in S'Range loop
            if S (J) = ',' then
               A (I) := Natural'Value (S (Start .. J-1)); I := I+1; Start := J+1;
            end if;
         end loop;
         A (I) := Natural'Value (S (Start .. S'Last)); return A;
      end;
   end Parse;
   procedure Decimal (S : String; X : out G.Big_Integer) is
      Digit : G.Big_Integer;
   begin
      if S'Length = 0 then raise Constraint_Error; end if;
      G.Set_UL (X,0);
      for Ch of S loop
         if Ch not in '0' .. '9' then raise Constraint_Error; end if;
         G.Multiply (X,GNATCOLL.GMP.Long (10));
         G.Set_UL (Digit,GNATCOLL.GMP.Unsigned_Long (Character'Pos(Ch)-Character'Pos('0')));
         G.Add (X,Digit);
      end loop;
   end Decimal;
   procedure Show (A : Natural_Array) is
   begin
      for I in A'Range loop
         if I /= A'First then Put (","); end if;
         declare V : constant String := Natural'Image (A (I)); begin Put (V (V'First+1 .. V'Last)); end;
      end loop;
      New_Line;
   end Show;
   procedure Need (OK : Boolean; Msg : String) is
   begin if not OK then raise Program_Error with Msg; end if; end Need;
   procedure Selftest is
      F : Family;
      Z, R : G.Big_Integer;
      L : constant Natural_Array (Positive'Last-2 .. Positive'Last) := (2,3,2);
      Empty : constant Natural_Array (1 .. 0) := (others => 0);
      Long_Year : Natural_Array (1 .. 47) := (others => 123);
      Too_Many : Natural_Array (1 .. 48) := (others => 2);
      Bad : Boolean;
      Checks : Natural := 0;
      procedure Reject (A : Natural_Array) is
      begin
         Bad := False;
         begin Build (F,A); exception when Constraint_Error => Bad := True; end;
         Need (Bad,"invalid family accepted"); Checks := Checks+1;
      end Reject;
   begin
      Reject (Empty); Reject ((1=>1)); Reject ((1=>124)); Reject (Too_Many); Reject (Long_Year);
      for I in 1 .. 3 loop
         Bad := False;
         begin Build (F,L,Fault_After_Row=>I); exception when Program_Error => Bad := True; end;
         Need (Bad,"fault injection not caught"); Checks := Checks+1;
         Bad := False;
         begin Endpoint_Weave_V16.Count (F,Z); exception when Program_Error => Bad := True; end;
         Need (Bad,"partially built family usable"); Checks := Checks+1;
      end loop;
      Build (F,L); Endpoint_Weave_V16.Count (F,Z);
      declare
         Other : Family;
         C : G.Big_Integer;
         Shift : constant Natural_Array (11 .. 13) := (2,3,2);
      begin Build (Other,Shift); Endpoint_Weave_V16.Count (Other,C); Need (C=Z,"shifted bounds"); Checks := Checks+1; end;
      Bad := False;
      begin Build (F,L); exception when Program_Error => Bad := True; end;
      Need (Bad,"duplicate Build allowed"); Checks := Checks+1;
      Endpoint_Weave_V16.Count (F,R); Need (R=Z,"duplicate build destroyed family"); Checks := Checks+1;
      G.Set_UL (R,0);
      Bad := False;
      begin declare A : constant Natural_Array := Unrank (F,R); begin Show(A); end; exception when Constraint_Error => Bad := True; end;
      Need (Bad,"rank zero accepted"); Checks := Checks+1;
      G.Set (R,Z); declare One : G.Big_Integer; begin G.Set_UL (One,1); G.Add (R,One); end; Bad := False;
      begin declare A : constant Natural_Array := Unrank (F,R); begin Show(A); end; exception when Constraint_Error => Bad := True; end;
      Need (Bad,"rank count+1 accepted"); Checks := Checks+1;
      Bad := False;
      begin Rank (F,(1=>1),R); exception when Constraint_Error => Bad := True; end;
      Need (Bad,"short word accepted"); Checks := Checks+1;
      Bad := False;
      begin Rank (F,(1,1,2,2,3,3,3),R); exception when Constraint_Error => Bad := True; end;
      Need (Bad,"bad multiplicity accepted"); Checks := Checks+1;
      Bad := False;
      begin Rank (F,(2,1,1,2,2,3,3),R); exception when Constraint_Error => Bad := True; end;
      Need (Bad,"bad first order accepted"); Checks := Checks+1;
      Bad := False;
      begin Rank (F,(1,2,2,2,1,3,3),R); exception when Constraint_Error => Bad := True; end;
      Need (Bad,"bad last order accepted"); Checks := Checks+1;
      Check_Arithmetic_Guard; Checks := Checks+2;
      Put_Line ("SELFTEST_PASS" & Natural'Image(Checks));
   end Selftest;
   F : Family;
   R, C : G.Big_Integer;
begin
   if Ada.Command_Line.Argument_Count = 1 and then Ada.Command_Line.Argument(1) = "--selftest" then
      Selftest; return;
   end if;
   if Ada.Command_Line.Argument_Count /= 0 then raise Constraint_Error; end if;
   Build (F, Parse (Get_Line)); Endpoint_Weave_V16.Count (F,C); Put_Line ("C " & G.Image(C));
   while not End_Of_File loop
      declare Line : constant String := Get_Line; begin
         if Line'Length < 3 or else Line(Line'First+1) /= ' ' then raise Constraint_Error; end if;
         case Line(Line'First) is
            when 'R' => Rank (F,Parse(Line(Line'First+2 .. Line'Last)),R); Put_Line ("R " & G.Image(R));
            when 'U' => Decimal (Line(Line'First+2 .. Line'Last),R); Put ("U "); Show(Unrank(F,R));
            when others => raise Constraint_Error;
         end case;
      end;
   end loop;
end Endpoint_Driver;
