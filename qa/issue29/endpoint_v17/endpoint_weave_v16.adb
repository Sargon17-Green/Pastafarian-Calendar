with Ada.Unchecked_Deallocation;
with GNATCOLL.GMP;

package body Endpoint_Weave_V16 is
   use G;
   procedure Free_Row is new Ada.Unchecked_Deallocation (Big_Row, Row_Access);
   procedure Require (OK : Boolean; Message : String) is
   begin
      if not OK then raise Program_Error with Message; end if;
   end Require;
   procedure Set_N (X : out G.Big_Integer; N : Natural) is
   begin
      G.Set_UL (X, GNATCOLL.GMP.Unsigned_Long (N));
   end Set_N;
   procedure Mul_N (X : in out G.Big_Integer; N : Natural) is
   begin
      G.Multiply (X, GNATCOLL.GMP.Long (N));
   end Mul_N;
   procedure Div_Small (X : in out G.Big_Integer; D : Positive) is
      Before, Check : G.Big_Integer;
   begin
      G.Set (Before, X);
      G.Divide (X, X, GNATCOLL.GMP.Unsigned_Long (D));
      G.Set (Check, X); Mul_N (Check, D);
      Require (Check = Before, "nonexact scalar division");
   end Div_Small;
   procedure Div_Big (X : in out G.Big_Integer; D : G.Big_Integer) is
      Before, Check : G.Big_Integer;
   begin
      Require (G.Sign (D) > 0, "nonpositive divisor");
      G.Set (Before, X); G.Divide (X, X, D);
      G.Set (Check, X); G.Multiply (Check, D);
      Require (Check = Before, "nonexact big division");
   end Div_Big;
   procedure Check_Arithmetic_Guard is
      X, D : G.Big_Integer;
      Caught : Boolean := False;
   begin
      Set_N (X, 3);
      begin Div_Small (X, 2); exception when Program_Error => Caught := True; end;
      Require (Caught, "scalar division guard missing");
      Caught := False; Set_N (X, 3); Set_N (D, 2);
      begin Div_Big (X, D); exception when Program_Error => Caught := True; end;
      Require (Caught, "big division guard missing");
   end Check_Arithmetic_Guard;
   procedure Binomial (N, K : Natural; Result : out G.Big_Integer) is
      Small : Natural;
   begin
      if K > N then Set_N (Result, 0); return; end if;
      Small := Natural'Min (K, N-K); Set_N (Result, 1);
      for J in 1 .. Small loop
         Mul_N (Result, N-Small+J); Div_Small (Result, J);
      end loop;
   end Binomial;
   overriding procedure Finalize (F : in out Family) is
   begin
      for I in F.Rows'Range loop
         if F.Rows (I) /= null then Free_Row (F.Rows (I)); end if;
      end loop;
      F.Ready := False; F.M := 0; F.N := 0; F.L := (others => 0);
   end Finalize;
   procedure Build (F : in out Family; Lengths : Natural_Array;
                    Fault_After_Row : Natural := 0) is
      M : constant Natural := Lengths'Length;
      Total : Natural := 0;
   begin
      Require (not F.Ready and then F.M = 0, "already built");
      if M not in 1 .. 47 or else Fault_After_Row > M then
         raise Constraint_Error with "invalid month count or fault selector";
      end if;
      for I in 1 .. M loop
         declare N : constant Natural := Lengths (Lengths'First + (I-1)); begin
            if N not in 2 .. 123 then raise Constraint_Error with "invalid length"; end if;
            Total := Total + N;
         end;
      end loop;
      if Total > 5778 then raise Constraint_Error with "year too long"; end if;
      begin
         F.M := M; F.N := Total;
         for I in 1 .. M loop F.L (I) := Lengths (Lengths'First + (I-1)); end loop;
         F.Rows (M) := new Big_Row (F.L (M) .. F.L (M));
         Require (Fault_After_Row /= M, "injected row allocation failure");
         Set_N (F.Rows (M) (F.L (M)), 1);
         for I in reverse 1 .. M-1 loop
            declare
               N : constant Positive := F.L (I);
               Hi : constant Positive := F.Rows (I+1)'Last;
               Lo : constant Positive := F.Rows (I+1)'First;
               Tail, Coef : G.Big_Integer;
            begin
               F.Rows (I) := new Big_Row (N .. N+Hi-1);
               Require (Fault_After_Row /= I, "injected row allocation failure");
               Set_N (Tail, 0); Binomial (N+Hi-3, Hi-1, Coef);
               for J in reverse 1 .. Hi loop
                  if J >= Lo then G.Add (Tail, F.Rows (I+1) (J)); end if;
                  G.Multiply (F.Rows (I) (N+J-1), Coef, Tail);
                  if J > 1 then Mul_N (Coef, J-1); Div_Small (Coef, N+J-3); end if;
               end loop;
            end;
         end loop;
         F.Ready := True;
      exception
         when others => Finalize (F); raise;
      end;
   end Build;
   procedure Count (F : Family; Result : out G.Big_Integer) is
   begin
      Require (F.Ready, "unbuilt family"); Set_N (Result, 0);
      for R in F.Rows (1)'Range loop G.Add (Result, F.Rows (1) (R)); end loop;
   end Count;
   subtype Buffer_Index is Positive range 1 .. 3;
   type Weight is limited record
      Q : Row_Access := null;
      O, S : Natural := 0;
      Total : G.Big_Integer;
   end record;
   type Weight_Array is array (Buffer_Index) of Weight;
   type Buffers is new Ada.Finalization.Limited_Controlled with record
      W : Weight_Array;
   end record;
   overriding procedure Finalize (B : in out Buffers);
   overriding procedure Finalize (B : in out Buffers) is
   begin
      for I in B.W'Range loop
         if B.W (I).Q /= null then Free_Row (B.W (I).Q); end if;
      end loop;
   end Finalize;
   procedure Init_Weight (F : Family; W : in out Weight; O, S : Natural) is
      Coef : G.Big_Integer;
   begin
      Require (O <= F.M and then S <= F.N, "weight init domain");
      W.O := O; W.S := S;
      if O = F.M then Set_N (W.Total, 1); return; end if;
      Set_N (W.Total, 0);
      declare Lo : constant Positive := F.Rows (O+1)'First; begin
         Binomial (S+Lo-1, Lo-1, Coef);
         for R in F.Rows (O+1)'Range loop
            if R > Lo then Mul_N (Coef, S+R-1); Div_Small (Coef, R-1); end if;
            G.Multiply (W.Q (R), F.Rows (O+1) (R), Coef);
            G.Add (W.Total, W.Q (R));
         end loop;
      end;
   end Init_Weight;
   procedure Down (F : Family; W : in out Weight) is
   begin
      Require (W.S > 0, "weight underflow");
      if W.O < F.M then
         Set_N (W.Total, 0);
         for R in F.Rows (W.O+1)'Range loop
            Mul_N (W.Q (R), W.S); Div_Small (W.Q (R), W.S+R-1);
            G.Add (W.Total, W.Q (R));
         end loop;
      end if;
      W.S := W.S-1;
   end Down;
   procedure Copy_Weight (F : Family; From : Weight; To : in out Weight) is
   begin
      To.O := From.O; To.S := From.S; G.Set (To.Total, From.Total);
      if From.O < F.M then
         for R in F.Rows (From.O+1)'Range loop G.Set (To.Q (R), From.Q (R)); end loop;
      end if;
   end Copy_Weight;
   type Edge is limited record
      Legal : Boolean := False;
      A, Block : G.Big_Integer;
   end record;
   type Edge_Array is array (Month_Index) of Edge;
   procedure Swap (X, Y : in out Buffer_Index) is
      T : constant Buffer_Index := X;
   begin X := Y; Y := T; end Swap;
   procedure Walk (F : Family; Ranking : Boolean; Word : Natural_Array;
                   Value : G.Big_Integer; Output : out Natural_Array;
                   Result : out G.Big_Integer) is
      B : Buffers;
      Edges : Edge_Array;
      Current : Buffer_Index := 1;
      Ahead : Buffer_Index := 2;
      Scratch : Buffer_Index := 3;
      O, C, S : Natural := 0;
      Remain : Natural_Array (Month_Index) := (others => 0);
      A, Q, Total, Parent, Sum_Blocks, Num, Den, Divisor, Check : G.Big_Integer;
      P, X, Chosen : Natural;
   begin
      Require (F.Ready and then Output'Length = F.N, "walk precondition");
      Count (F, Total);
      if Ranking then
         if Word'Length /= F.N then raise Constraint_Error with "bad word length"; end if;
      elsif G.Sign (Value) <= 0 or else Value > Total then
         raise Constraint_Error with "rank outside family";
      end if;
      G.Set (Q, Value); Set_N (Result, 1); Set_N (A, 1);
      for I in B.W'Range loop B.W (I).Q := new Big_Row (1 .. F.N); end loop;
      Init_Weight (F, B.W (Current), 0, 0);
      Init_Weight (F, B.W (Ahead), 1, F.L (1)-1);
      for Pos in 1 .. F.N loop
         G.Multiply (Parent, A, B.W (Current).Total);
         for J in 1 .. F.M loop Edges (J).Legal := False; end loop;
         if S > 0 then
            Copy_Weight (F, B.W (Current), B.W (Scratch)); Down (F, B.W (Scratch));
            P := S; Set_N (Num, 1); Set_N (Den, 1);
            for J in reverse C+1 .. O loop
               X := Remain (J); Require (X > 0 and then P >= X, "bad residual");
               if J = C+1 and then X = 1 then
                  G.Multiply (Edges (J).A, A, Num);
                  G.Set (Divisor, Den); Mul_N (Divisor, S);
                  Div_Big (Edges (J).A, Divisor);
                  Edges (J).Legal := True;
               else
                  Require (P > 1, "invalid prefix factor");
                  Mul_N (Num, P); Mul_N (Den, P-1);
                  if X > 1 then
                     G.Multiply (Edges (J).A, A, Num); Mul_N (Edges (J).A, X-1);
                     G.Set (Divisor, Den); Mul_N (Divisor, S);
                     Div_Big (Edges (J).A, Divisor); Edges (J).Legal := True;
                  end if;
               end if;
               if Edges (J).Legal then
                  G.Multiply (Edges (J).Block, Edges (J).A, B.W (Scratch).Total);
               end if;
               P := P-X;
            end loop;
            Require (P = 0, "prefix sum mismatch");
         end if;
         if O < F.M then
            X := F.L (O+1)-1;
            Require (B.W (Ahead).O = O+1 and then B.W (Ahead).S = S+X, "ahead mismatch");
            Binomial (S+X, X, Edges (O+1).A); G.Multiply (Edges (O+1).A, A);
            Mul_N (Edges (O+1).A, X); Div_Small (Edges (O+1).A, S+X);
            G.Multiply (Edges (O+1).Block, Edges (O+1).A, B.W (Ahead).Total);
            Edges (O+1).Legal := True;
         end if;
         Set_N (Sum_Blocks, 0);
         for J in 1 .. F.M loop
            if Edges (J).Legal then
               Require (G.Sign (Edges (J).Block) > 0, "zero edge");
               G.Add (Sum_Blocks, Edges (J).Block);
            end if;
         end loop;
         Require (Sum_Blocks = Parent, "branch sum mismatch");
         Chosen := 0;
         for J in 1 .. F.M loop
            if Edges (J).Legal then
               if Ranking then
                  X := Word (Word'First + (Pos-1));
                  if J < X then G.Add (Result, Edges (J).Block);
                  elsif J = X then Chosen := J; exit;
                  else exit;
                  end if;
               elsif Q > Edges (J).Block then G.Subtract (Q, Edges (J).Block);
               else Chosen := J; exit;
               end if;
            end if;
         end loop;
         if Chosen = 0 then raise Constraint_Error with "illegal word or rank"; end if;
         Output (Output'First + (Pos-1)) := Chosen;
         G.Set (A, Edges (Chosen).A);
         if Chosen = O+1 then
            O := O+1; Remain (O) := F.L (O)-1; S := S+Remain (O);
            Swap (Current, Ahead);
            if O < F.M then Init_Weight (F, B.W (Ahead), O+1, S+F.L (O+1)-1); end if;
         else
            Remain (Chosen) := Remain (Chosen)-1; S := S-1;
            if Remain (Chosen) = 0 then Require (Chosen = C+1, "close order"); C := C+1; end if;
            Swap (Current, Scratch);
            if O < F.M then Down (F, B.W (Ahead)); end if;
         end if;
         G.Multiply (Check, A, B.W (Current).Total);
         Require (B.W (Current).O = O and then B.W (Current).S = S and then
                  Check = Edges (Chosen).Block, "chosen count mismatch");
      end loop;
      Require (O = F.M and then C = F.M and then S = 0 and then
               A = GNATCOLL.GMP.Long (1) and then B.W (Current).Total = GNATCOLL.GMP.Long (1)
               and then (Ranking or else Q = GNATCOLL.GMP.Long (1)), "bad terminal");
   end Walk;
   procedure Rank (F : Family; Word : Natural_Array; Result : out G.Big_Integer) is
      Output : Natural_Array (1 .. F.N);
      Dummy : G.Big_Integer;
   begin Set_N (Dummy, 0); Walk (F, True, Word, Dummy, Output, Result); end Rank;
   function Unrank (F : Family; Value : G.Big_Integer) return Natural_Array is
      Output : Natural_Array (1 .. F.N);
      Empty : constant Natural_Array (1 .. 0) := (others => 0);
      Dummy : G.Big_Integer;
   begin Walk (F, False, Empty, Value, Output, Dummy); return Output; end Unrank;
end Endpoint_Weave_V16;
