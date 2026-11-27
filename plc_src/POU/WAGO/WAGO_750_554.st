(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : WAGO
 Name       : WAGO_750_554
 Type       : FUNCTION
===============================================================================
*)

FUNCTION WAGO_750_554 : WORD
(*
Перевод значений 4..20 мА в единицы АЦП выходов модуля
*)
VAR_INPUT
  DAC : REAL;  (*Миллиамперы*)
END_VAR

(*----- IMPLEMENTATION -----*)
IF (DAC < 4) THEN WAGO_750_554 := 4; RETURN;END_IF;
WAGO_750_554 := REAL_TO_WORD((DAC - REAL#4)/REAL#0.00048828873); (*0.00024414435);*)
END_FUNCTION
