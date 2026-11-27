(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : WAGO
 Name       : WAGO_750_550
 Type       : FUNCTION
===============================================================================
*)

FUNCTION WAGO_750_550 : WORD
(* Перевод из единиц АЦП в значение 0-10В *)
VAR_INPUT
	DAC: REAL;	(*Единицы АЦП*)
END_VAR

(*----- IMPLEMENTATION -----*)
WAGO_750_550 := REAL_TO_WORD(DAC/REAL#0.0006104);
END_FUNCTION
