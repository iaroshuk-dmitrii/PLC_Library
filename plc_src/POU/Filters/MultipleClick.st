(*
===============================================================================
 Project    : PLC_Library
 Device     : -
 Path       : Filters
 Name       : MultipleClick
 Type       : FUNCTION_BLOCK
===============================================================================
*)

FUNCTION_BLOCK MultipleClick
(*
	Детектор серии кликов кнопки (одиночный/двойной/тройной клик).
	Считает нажатия, пока пауза между ними не превысит TimeToWait, затем фиксирует
	результат на выходах Click1/Click2/Click3 на время TimeRelease.
*)
VAR_INPUT
	In: BOOL;(* Вход кнопки *)
	TimeToWait: TIME:=T#500MS; (* Максимальное время между нажатиями *)
	TimeRelease: TIME:=T#0S; (* Время удержания выхода*)
END_VAR
VAR_OUTPUT
	Click1: BOOL;(* Было сделано 1 нажатие *)
	Click2: BOOL;(* Было сделано 2 нажатия *)
	Click3: BOOL;(* Было сделано 3 нажатия *)
	Click: WORD;(* Количество нажатий *)
END_VAR
VAR
	R_TRIG_BTN: R_TRIG;
	TOF_Click: TOF;
	CurrentClick: WORD := 0;
	TP_Release: TP;
	F_TRIG_Click: F_TRIG;
END_VAR

(*----- IMPLEMENTATION -----*)
R_TRIG_BTN(CLK:=In);
TOF_Click(IN:=R_TRIG_BTN.Q, PT:=TimeToWait);

IF TOF_Click.Q AND R_TRIG_BTN.Q THEN
	CurrentClick:=CurrentClick+1;
END_IF

F_TRIG_Click(CLK:=TOF_Click.Q);
TP_Release(IN:=F_TRIG_Click.Q, PT:=TimeRelease);

IF F_TRIG_Click.Q THEN
	Click:=CurrentClick;
	CurrentClick:=0;
END_IF

IF TP_Release.Q THEN
	Click1 := (Click = 1);
	Click2 := (Click = 2);
	Click3 := (Click = 3);
ELSE
	Click:=0;
	Click1 := 0;
	Click2 := 0;
	Click3 := 0;
END_IF
END_FUNCTION_BLOCK
