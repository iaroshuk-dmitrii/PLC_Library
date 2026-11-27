(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : WAGO
 Name       : WAGO_750_483
 Type       : FUNCTION
===============================================================================
*)

FUNCTION WAGO_750_483 : REAL
VAR_INPUT
	DAC: WORD;	(*Единицы АЦП*)
END_VAR

(*----- IMPLEMENTATION -----*)
WAGO_750_483 := WORD_TO_REAL(DAC)*REAL#0.000915555284; (*0,00091555528427991*)
END_FUNCTION
