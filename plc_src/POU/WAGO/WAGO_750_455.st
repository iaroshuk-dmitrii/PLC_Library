(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : WAGO
 Name       : WAGO_750_455
 Type       : FUNCTION
===============================================================================
*)

FUNCTION WAGO_750_455 : REAL
(* Перевод из единиц АЦП в значение 0...20 мА *)
VAR_INPUT
	ADC: WORD;
END_VAR

(*----- IMPLEMENTATION -----*)
WAGO_750_455:= REAL#4.0+WORD_TO_REAL(ADC)*REAL#4.8828125E-004; (*0,00048828125*)
END_FUNCTION
