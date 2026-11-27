(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : WAGO
 Name       : WAGO_750_552
 Type       : FUNCTION
===============================================================================
*)

FUNCTION WAGO_750_552 : WORD
(* Перевод из единиц АЦП в значение ...*)
VAR_INPUT
	DAC: REAL;	(*Единицы АЦП*)
END_VAR

(*----- IMPLEMENTATION -----*)
WAGO_750_552 := REAL_TO_WORD(DAC/REAL#0.0006104);
END_FUNCTION
