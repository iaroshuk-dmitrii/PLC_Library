(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : Structs
 Name       : AnalogValueState
 Type       : DUT
 Exported   : 2026-07-31 11:16:16
===============================================================================
*)

{attribute 'qualified_only'}
{attribute 'strict'}
TYPE AnalogValueState:
(
	undefined := INT#0,	(* 0 - не определено *)
	fail_hi := INT#5,	(* 5 - аварийный по верхнему уровню *)
	warn_hi := INT#4,	(* 4 - предупредительный по верхнему уровню, *)
	normal := INT#1,	(* 1 - норма *)
	warn_low := INT#2,	(* 2 - предупредительный по нижнему уровню *)
	fail_low := INT#3,	(* 3 - аварийный по нижнему уровню *)
	no_signal := - INT#1	(* -1 - нет связи с датчиком *)
) := undefined;
END_TYPE

