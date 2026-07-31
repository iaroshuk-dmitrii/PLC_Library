(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : Fastwel
 Name       : AIM727_AI
 Type       : FUNCTION
 Exported   : 2026-07-31 11:16:16
===============================================================================
*)

FUNCTION AIM727_AI : REAL
(*
Перевод значений входов модуля AIM727 из единиц АЦП в 0..40 V
*)
VAR_INPUT
	ADC: DINT;	(*Единицы АЦП*)
END_VAR

(*----- IMPLEMENTATION -----*)
AIM727_AI := DINT_TO_REAL(ADC)*REAL#4.768372E-006;
END_FUNCTION
