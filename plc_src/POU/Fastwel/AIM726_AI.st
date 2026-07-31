(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : Fastwel
 Name       : AIM726_AI
 Type       : FUNCTION
===============================================================================
*)

FUNCTION AIM726_AI : REAL
(*
	Перевод значений входов модуля AIM726 из единиц АЦП в 0..40 В
*)
VAR_INPUT
	ADC : DWORD; (* Единицы АЦП *)
END_VAR
(*----- IMPLEMENTATION -----*)
AIM726_AI := DWORD_TO_REAL(ADC) * REAL#4.768372E-006;
END_FUNCTION
