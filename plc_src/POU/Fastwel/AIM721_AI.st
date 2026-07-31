(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : Fastwel
 Name       : AIM721_AI
 Type       : FUNCTION
===============================================================================
*)

FUNCTION AIM721_AI : REAL
(*
	Перевод значений входов модуля AIM721 из единиц АЦП в 0..20 мА
*)
VAR_INPUT
	ADC : DINT; (* Единицы АЦП *)
END_VAR

(*----- IMPLEMENTATION -----*)
AIM721_AI := DINT_TO_REAL(ADC)*REAL#2.40802793E-006;
END_FUNCTION
