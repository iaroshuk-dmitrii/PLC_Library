(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : WAGO
 Name       : WAGO_750_555
 Type       : FUNCTION
===============================================================================
*)

FUNCTION WAGO_750_555 : WORD
(*
Перевод значений 4..20 мА в единицы АЦП выходов модуля
*)
VAR_INPUT
  DAC : REAL; (*Миллиамперы*)
END_VAR

(*----- IMPLEMENTATION -----*)
WAGO_750_555 := REAL_TO_WORD((DAC - REAL#4.0)/REAL#0.00048829);
END_FUNCTION
