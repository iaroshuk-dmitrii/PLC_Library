(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : WAGO
 Name       : WAGO_750_497
 Type       : FUNCTION
===============================================================================
*)

FUNCTION WAGO_750_497 : REAL
(*  Перевод из единиц АЦП в значение 0-10 В*)
VAR_INPUT
	DAC: WORD;	(*Единицы АЦП*)
END_VAR

(*----- IMPLEMENTATION -----*)
WAGO_750_497:= WORD_TO_REAL(DAC)*REAL#0.0003051757812;
END_FUNCTION
