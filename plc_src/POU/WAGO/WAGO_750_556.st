(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : WAGO
 Name       : WAGO_750_556
 Type       : FUNCTION
===============================================================================
*)

FUNCTION WAGO_750_556 : WORD
(*
Перевод значений -10..+10 В в единицы АЦП выходов модуля
*)
VAR_INPUT
  DAC : REAL; (*Вольты*)
END_VAR

(*----- IMPLEMENTATION -----*)
WAGO_750_556 := REAL_TO_WORD(DAC/REAL#0.000305186);
END_FUNCTION
