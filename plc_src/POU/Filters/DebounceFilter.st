(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : Filters
 Name       : DebounceFilter
 Type       : FUNCTION_BLOCK
===============================================================================
*)

FUNCTION_BLOCK DebounceFilter
(* Фильтр по времени. Задержка включения/выключения (TON + TOF). Отсекает импульсы короче заданного времени и «склеивает» короткие провалы *)
VAR_INPUT
    xIn  : BOOL;
    tOn  : TIME := T#20MS;   // TRUE должен продержаться не меньше tOn
    tOff : TIME := T#20MS;   // FALSE должен продержаться не меньше tOff
END_VAR
VAR_OUTPUT
    xOut : BOOL; // Отфильтрованный сигнал
END_VAR
VAR
    tonRise : TON;
    tonFall : TON;
END_VAR

(*----- IMPLEMENTATION -----*)
// Запуск задержки на включение: вход TRUE, а выход ещё FALSE
tonRise(IN := xIn AND NOT xOut, PT := tOn);

// Запуск задержки на выключение: вход FALSE, а выход ещё TRUE
tonFall(IN := NOT xIn AND xOut, PT := tOff);

// Принятие нового состояния после выдержки
IF tonRise.Q THEN
    xOut := TRUE;
END_IF;

IF tonFall.Q THEN
    xOut := FALSE;
END_IF;
END_FUNCTION_BLOCK
