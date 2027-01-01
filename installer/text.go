package main

type words struct {
	lang, where, browse, desktop, launch, install, update, remove, help, close, play, pick, searching, copying, done, updated, removed, askRemove, askCancel,
	needGame, otherVersion, notFound, willInstall, willUpdate, same, running, noSpace, failed, notOurs, noShortcut string
}

var ru = words{
	lang: "English", where: "Папка с игрой Plants vs. Zombies:", browse: "Обзор...", desktop: "Сделать ярлык на рабочем столе", launch: "Запустить игру после установки",
	install: "Установить", update: "Обновить", remove: "Удалить мод", help: "Какая версия нужна?", close: "Закрыть", play: "Играть",
	pick: "Выбери папку, где лежит Plants vs. Zombies", searching: "Ищу игру...", copying: "Ставлю мод: %d%%", done: "Готово! Мод установлен сюда:\n%s", updated: "Готово! Мод обновлён до версии %s. Сохранения на месте.",
	removed: "Мод перемещён в корзину. Оригинальная игра не тронута.", askRemove: "Переместить мод в корзину вместе с его сохранениями?\n\n%s\n\nОригинальная игра останется на месте.", askCancel: "Установка ещё идёт. Подожди немного.",
	needGame:     "Игра не нашлась сама. Нажми «Обзор...» и укажи папку, где лежит PlantsVsZombies.exe.",
	otherVersion: "Игра найдена, но версия не та. Нужна английская 1.0.0.1051, самая первая, 2009 года. Game of the Year из Steam и EA App не подходит.",
	notFound:     "В этой папке нет PlantsVsZombies.exe. Укажи папку, где лежит сама игра.",
	willInstall:  "Игра подходит. Мод встанет в отдельную папку, оригинал не изменится:\n%s", willUpdate: "Мод уже стоит здесь (версия %s). Обновлю до %s, сохранения останутся.", same: "Здесь уже стоит эта версия (%s). Можно установить её поверх, сохранения останутся.",
	running: "Мод сейчас запущен. Закрой игру и попробуй ещё раз.", noSpace: "На диске мало места: нужно около %d МБ.", failed: "Не получилось установить:\n%s",
	notOurs: "Эту папку создал не установщик, поэтому удалять её я не буду. Удали её сам, если она больше не нужна.", noShortcut: "Мод установлен, но ярлык не создался. Запускай «PvZ Overgrave.exe» из папки мода.",
}

var en = words{
	lang: "Русский", where: "Plants vs. Zombies folder:", browse: "Browse...", desktop: "Create a desktop shortcut", launch: "Start the game when done",
	install: "Install", update: "Update", remove: "Remove the mod", help: "Which version do I need?", close: "Close", play: "Play",
	pick: "Choose the folder with Plants vs. Zombies", searching: "Looking for the game...", copying: "Installing: %d%%", done: "Done! The mod is installed here:\n%s", updated: "Done! The mod is updated to version %s. Your saves are kept.",
	removed: "The mod is in the Recycle Bin. The original game is untouched.", askRemove: "Move the mod and its saves to the Recycle Bin?\n\n%s\n\nThe original game stays where it is.", askCancel: "The installation is still running. Please wait a moment.",
	needGame:     "The game was not found. Click \"Browse...\" and choose the folder with PlantsVsZombies.exe.",
	otherVersion: "The game is here, but it is a different version. The mod needs English 1.0.0.1051, the first release from 2009. Game of the Year from Steam or the EA App does not work.",
	notFound:     "There is no PlantsVsZombies.exe in this folder. Choose the folder with the game itself.",
	willInstall:  "This game works. The mod goes into its own folder, the original stays as it is:\n%s", willUpdate: "The mod is already here (version %s). It will be updated to %s, your saves are kept.", same: "This version (%s) is already here. You can install it again, your saves are kept.",
	running: "The mod is running. Close the game and try again.", noSpace: "Not enough disk space: about %d MB is needed.", failed: "The installation failed:\n%s",
	notOurs: "This folder was not created by the installer, so it will not be removed. Delete it yourself if you no longer need it.", noShortcut: "The mod is installed, but the shortcut was not created. Start \"PvZ Overgrave.exe\" from the mod folder.",
}
