(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : Fastwel
 Name       : AIM722_AI
 Type       : FUNCTION
 Exported   : 2026-07-31 11:16:16
===============================================================================
*)

FUNCTION AIM722_AI : REAL
(*
Перевод значений входов модуля AIM722 из единиц АЦП в 0..20 мА
*)
VAR_INPUT
	ADC: DINT;
END_VAR

(*----- IMPLEMENTATION -----*)
AIM722_AI := DINT_TO_REAL(ADC)*REAL#2.384185791015625E-006;
END_FUNCTION
