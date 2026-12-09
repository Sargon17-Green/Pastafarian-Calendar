with Ada.Real_Time;
with Ada.Text_IO;
with Interfaces.C;

package body Normative_Oracle is
   use BI;
   use Ada.Real_Time;
   use type Interfaces.C.int;
   use type Interfaces.C.unsigned;

   type Buffer is array (Positive range 1 .. 32 * 1024 * 1024) of Character;
   pragma Volatile_Components (Buffer);
   type Buffer_Access is access Buffer;
   Pool : constant Buffer_Access := new Buffer;

   type Counter is mod 2 ** 32;
   Sink : Counter := 16#12345678#;
   type PID_Array is array (Positive range 1 .. 3) of Interfaces.C.int;

   function C_Fork return Interfaces.C.int
     with Import, Convention => C, External_Name => "fork";
   function C_Sleep (Seconds : Interfaces.C.unsigned) return Interfaces.C.unsigned
     with Import, Convention => C, External_Name => "sleep";
   function C_Waitpid
     (PID : Interfaces.C.int;
      Status : access Interfaces.C.int;
      Options : Interfaces.C.int) return Interfaces.C.int
     with Import, Convention => C, External_Name => "waitpid";
   procedure C_Exit (Status : Interfaces.C.int)
     with Import, Convention => C, External_Name => "_exit";
   pragma No_Return (C_Exit);

   Pids_Probe_Done : Boolean := False;

   procedure Pids_Probe is
      PIDs : PID_Array;
      Count : Natural := 0;
      Denied : Boolean := False;
      Child : Interfaces.C.int;
      Status : aliased Interfaces.C.int := 0;
   begin
      -- The traced process plus two children exactly fills pids.max = 3.
      -- The third fork must be rejected by the same cgroup.
      for Attempt in 1 .. 3 loop
         Child := C_Fork;
         if Child = 0 then
            declare
               Remaining : constant Interfaces.C.unsigned := C_Sleep (1);
            begin
               if Remaining > 1 then
                  C_Exit (2);
               else
                  C_Exit (0);
               end if;
            end;
         elsif Child > 0 then
            Count := Count + 1;
            PIDs (Count) := Child;
         else
            Denied := True;
            exit;
         end if;
      end loop;

      for I in 1 .. Count loop
         if C_Waitpid (PIDs (I), Status'Access, 0) /= PIDs (I) then
            raise Program_Error;
         end if;
      end loop;

      if Count /= 2 or else not Denied then
         raise Program_Error;
      end if;
   end Pids_Probe;

   procedure Burn_CPU is
      Deadline : constant Ada.Real_Time.Time :=
        Ada.Real_Time.Clock + Ada.Real_Time.Milliseconds (400);
      X : Counter := 16#12345678#;
   begin
      while Ada.Real_Time.Clock < Deadline loop
         X := X * 1664525 + 1013904223;
      end loop;
      Sink := Sink xor X;
      if Sink = 0 then
         Sink := 1;
      end if;
   end Burn_CPU;

   function Calendar_Date (C, T : Big_Integer) return Calendar_Result is
      F : Ada.Text_IO.File_Type;
      function Result (Y, K, D, M, MD : Integer) return Calendar_Result is
        (To_Big_Integer (Y), K, To_Big_Integer (D), M, To_Big_Integer (MD));
   begin
      if not Pids_Probe_Done then
         Pids_Probe;
         Pids_Probe_Done := True;
      end if;
      Burn_CPU;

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

begin
   -- Commit 32 MiB of resident pages inside the target cgroup.
   for Page in 0 .. 8191 loop
      Pool (1 + Page * 4096) := 'V';
   end loop;
end Normative_Oracle;
