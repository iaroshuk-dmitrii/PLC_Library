(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : WAGO
 Name       : WAGO_750_480
 Type       : FUNCTION
===============================================================================
*)

FUNCTION WAGO_750_480 : REAL
VAR_INPUT
	DAC: WORD;	(*Единицы АЦП*)
END_VAR

(*----- IMPLEMENTATION -----*)
WAGO_750_480 := WORD_TO_REAL(DAC)*REAL#0.0006103515625;
END_FUNCTION
