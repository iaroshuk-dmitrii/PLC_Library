(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : WAGO
 Name       : WAGO_750_563
 Type       : FUNCTION
===============================================================================
*)

FUNCTION WAGO_750_563 : WORD
(* Перевод значений 0..20 мА в единицы АЦП выходов модуля *)
VAR_INPUT
  DAC : REAL; (*Миллиамперы*)
END_VAR

(*----- IMPLEMENTATION -----*)
WAGO_750_563 := REAL_TO_WORD(DAC/REAL#0.000305186);
END_FUNCTION
