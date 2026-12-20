MundoDistorsion_MapScripts::
	.byte 0

@ Evento de prueba: regala un Pokémon y lanza un combate para probar el healthbox.
MundoDistorsion_EventScript_Tester::
	lock
	faceplayer
	getpartysize
	goto_if_ne VAR_RESULT, 0, MundoDistorsion_EventScript_TesterBattle
	msgbox MundoDistorsion_Text_TesterGift, MSGBOX_DEFAULT
	givemon SPECIES_BAGON, 6
	playfanfare MUS_OBTAIN_ITEM
	message MundoDistorsion_Text_TesterReceived
	waitmessage
	waitfanfare
MundoDistorsion_EventScript_TesterBattle::
	msgbox MundoDistorsion_Text_TesterAskDouble, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, MundoDistorsion_EventScript_TesterDouble
	msgbox MundoDistorsion_Text_TesterAskBattle, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MundoDistorsion_EventScript_TesterNo
	special HealPlayerParty
	setwildbattle SPECIES_PIDGEY, 5
	dowildbattle
	special HealPlayerParty
	msgbox MundoDistorsion_Text_TesterAfter, MSGBOX_DEFAULT
	release
	end

MundoDistorsion_EventScript_TesterDouble::
	getpartysize
	goto_if_ge VAR_RESULT, 2, MundoDistorsion_EventScript_TesterDoubleStart
	msgbox MundoDistorsion_Text_TesterGift2, MSGBOX_DEFAULT
	givemon SPECIES_RALTS, 7
	playfanfare MUS_OBTAIN_ITEM
	message MundoDistorsion_Text_TesterReceived2
	waitmessage
	waitfanfare
MundoDistorsion_EventScript_TesterDoubleStart::
	special HealPlayerParty
	setwildbattle SPECIES_PIDGEY, 5, ITEM_NONE, SPECIES_POOCHYENA, 6
	dowildbattle
	special HealPlayerParty
	msgbox MundoDistorsion_Text_TesterAfter, MSGBOX_DEFAULT
	release
	end

MundoDistorsion_EventScript_TesterNo::
	msgbox MundoDistorsion_Text_TesterNo, MSGBOX_DEFAULT
	release
	end

MundoDistorsion_Text_TesterGift:
	.string "¡Hola, {PLAYER}!\n"
	.string "Vas a necesitar un compañero.\p"
	.string "Toma, cuídalo bien.$"

MundoDistorsion_Text_TesterReceived:
	.string "¡{PLAYER} recibió a BAGON!$"

MundoDistorsion_Text_TesterAskBattle:
	.string "¿Quieres un combate de prueba\n"
	.string "contra un PIDGEY?$"

MundoDistorsion_Text_TesterAfter:
	.string "¡Buen combate! Tu equipo ya\n"
	.string "está curado. Vuelve cuando quieras.$"

MundoDistorsion_Text_TesterNo:
	.string "Cuando quieras, aquí estaré.$"

MundoDistorsion_Text_TesterAskDouble:
	.string "¿Quieres un combate doble\n"
	.string "contra PIDGEY y POOCHYENA?$"

MundoDistorsion_Text_TesterGift2:
	.string "Para un combate doble necesitas\n"
	.string "dos Pokémon. ¡Llévate este también!$"

MundoDistorsion_Text_TesterReceived2:
	.string "¡{PLAYER} recibió a RALTS!$"
