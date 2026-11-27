(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : WAGO
 Name       : WAGO_750_461_000_007
 Type       : FUNCTION
===============================================================================
*)

FUNCTION WAGO_750_461_000_007 : REAL
VAR_INPUT
	ADC: WORD;
END_VAR

(*----- IMPLEMENTATION -----*)
IF ADC = WORD#8500 THEN WAGO_750_461_000_007:=-REAL#10000;
ELSE WAGO_750_461_000_007 := WORD_TO_REAL(ADC)/REAL#2;
END_IF;
END_FUNCTION
