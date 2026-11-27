(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : WAGO
 Name       : WAGO_750_461
 Type       : FUNCTION
===============================================================================
*)

FUNCTION WAGO_750_461 : REAL
(* Перевод из единиц АЦП в температуру (градус Цельсия) *)
VAR_INPUT
	ADC: INT;	(*Единицы АЦП*)
END_VAR

(*----- IMPLEMENTATION -----*)
IF ADC = INT#8500 OR ADC = -INT#32767 THEN WAGO_750_461:=-REAL#10000;
ELSE WAGO_750_461 := INT_TO_REAL(ADC)*REAL#0.1;
END_IF;
END_FUNCTION
