(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : WAGO
 Name       : WAGO_750_468
 Type       : FUNCTION
===============================================================================
*)

FUNCTION WAGO_750_468 : REAL
(* Перевод из единиц АЦП в 0-10В *)
VAR_INPUT
	DAC: WORD;	(*Единицы АЦП*)
END_VAR

(*----- IMPLEMENTATION -----*)
WAGO_750_468 := WORD_TO_REAL(DAC)*REAL#0.00030525030525030;
END_FUNCTION
