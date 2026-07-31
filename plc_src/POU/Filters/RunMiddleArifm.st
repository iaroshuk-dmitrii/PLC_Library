(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : Filters
 Name       : RunMiddleArifm
 Type       : FUNCTION_BLOCK
===============================================================================
*)

FUNCTION_BLOCK RunMiddleArifm
(*
Скользящая средняя
*)
VAR_INPUT
	In : REAL; (* Входное значение *)
	N : INT:=32; (* Размер выборки 0...32 *)
	RST : BOOL; (* Сброс/переинициализация буфера текущим значением In *)
END_VAR
VAR_OUTPUT
	Y : REAL; (* Значение скользящей средней *)
END_VAR
VAR
	init: BOOL;
	buffer : ARRAY[0..31] OF REAL;
	i: INT;
	nEff: INT;
END_VAR
(*----- IMPLEMENTATION -----*)
nEff := LIMIT(0, N, 32);

IF NOT init OR RST OR nEff = 0 THEN
	init := TRUE;
	FOR i := 0 TO nEff - 1 DO
		buffer[i] := In;
	END_FOR;
	Y := In;
ELSE
	IF i >= nEff - 1 THEN i := 0; ELSE i := i + 1; END_IF;
	Y := Y + (In - buffer[i]) / INT_TO_REAL(nEff);
	buffer[i] := In;
END_IF;
END_FUNCTION_BLOCK
