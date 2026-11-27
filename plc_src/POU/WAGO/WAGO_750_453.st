(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : WAGO
 Name       : WAGO_750_453
 Type       : FUNCTION
===============================================================================
*)

FUNCTION WAGO_750_453 : REAL
(* Перевод из единиц АЦП в значение 0...20 мА*)
VAR_INPUT
	DAC: WORD;
END_VAR

(*----- IMPLEMENTATION -----*)
WAGO_750_453:= WORD_TO_REAL(DAC)*REAL#0.0006105;
(* 																	  0.00061048197551967278166112145538903e-4*)
END_FUNCTION
