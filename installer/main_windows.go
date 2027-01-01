package main

import (
	_ "embed"
	"errors"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"syscall"
	"unsafe"
)

//go:embed mod.dat
var modData []byte

var (
	user32  = syscall.NewLazyDLL("user32.dll")
	kernel  = syscall.NewLazyDLL("kernel32.dll")
	shell32 = syscall.NewLazyDLL("shell32.dll")
	ole32   = syscall.NewLazyDLL("ole32.dll")
	quiet   bool
)

func w(s string) uintptr { p, _ := syscall.UTF16PtrFromString(s); return uintptr(unsafe.Pointer(p)) }

const helpURL = "https://stysoleg.github.io/pvz-overgrave/install.html#version"

func openHelp() {
	shell32.NewProc("ShellExecuteW").Call(0, w("open"), w(helpURL), 0, 0, 1)
}

const title = "PvZ: Overgrave " + Version

func box(text string, flags uintptr) int {
	if quiet {
		fmt.Println(text)
		return 1
	}
	r, _, _ := user32.NewProc("MessageBoxW").Call(0, w(text), w(title), flags|0x10000)
	return int(r)
}

type browseInfo struct {
	owner, root, name, title uintptr
	flags                    uint32
	fn, param                uintptr
	image                    int32
}

func pick(text string) string {
	ole32.NewProc("OleInitialize").Call(0)
	var name [260]uint16
	t, _ := syscall.UTF16PtrFromString(text)
	bi := browseInfo{name: uintptr(unsafe.Pointer(&name[0])), title: uintptr(unsafe.Pointer(t)), flags: 0x1 | 0x10 | 0x40 | 0x200}
	id, _, _ := shell32.NewProc("SHBrowseForFolderW").Call(uintptr(unsafe.Pointer(&bi)))
	if id == 0 {
		return ""
	}
	buf := make([]uint16, 32768)
	shell32.NewProc("SHGetPathFromIDListEx").Call(id, uintptr(unsafe.Pointer(&buf[0])), uintptr(len(buf)), 0)
	ole32.NewProc("CoTaskMemFree").Call(id)
	return syscall.UTF16ToString(buf)
}

// guess looks beside the installer and one level down.
func guess() string {
	self, _ := os.Executable()
	d := filepath.Dir(self)
	c := []string{d}
	if es, err := os.ReadDir(d); err == nil {
		for _, e := range es {
			if e.IsDir() {
				c = append(c, filepath.Join(d, e.Name()))
			}
		}
	}
	c = append(c, `C:\Program Files (x86)\PopCap Games\Plants vs. Zombies`, `C:\Program Files\PopCap Games\Plants vs. Zombies`)
	best := ""
	for _, p := range c {
		if _, err := findOriginal(p); err == nil {
			if exists(filepath.Join(p, ModExe)) {
				return p
			}
			if best == "" {
				best = p
			}
		}
	}
	return best
}

func shortcut(dir string) error {
	cmd := exec.Command("powershell", "-NoProfile", "-NonInteractive", "-Command",
		`$s=(New-Object -ComObject WScript.Shell).CreateShortcut([IO.Path]::Combine([Environment]::GetFolderPath('Desktop'),'PvZ Overgrave.lnk'));$s.TargetPath=$env:OVGR_DIR+'\PvZ Overgrave.exe';$s.WorkingDirectory=$env:OVGR_DIR;$s.Save()`)
	cmd.Env = append(os.Environ(), "OVGR_DIR="+dir)
	cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true}
	return cmd.Run()
}

func main() {
	kernel.NewProc("SetConsoleOutputCP").Call(65001)
	kernel.NewProc("SetConsoleTitleW").Call(w(title))
	fmt.Printf("\n  %s\n  Sunless Team\n\n", title)
	src := ""
	if len(os.Args) == 3 && os.Args[1] == "--quiet" {
		quiet, src = true, os.Args[2]
	} else {
		src = guess()
		if src != "" && box("Нашёл игру:\n\n"+src+"\n\nСтавим мод для неё?\n\n«Нет»: выбрать другую папку.", 0x24) != 6 {
			src = ""
		}
	}
	var exe []byte
	for {
		if src == "" {
			fmt.Println("  Выбери папку с игрой...")
			src = pick("Выбери папку, где лежит Plants vs. Zombies")
			if src == "" {
				return
			}
		}
		var err error
		if exe, err = findOriginal(src); err == nil {
			break
		}
		msg := "В этой папке нет PlantsVsZombies.exe. Выбери папку, где лежит сама игра."
		if errors.Is(err, errVersion) {
			msg = "Игра найдена, но это другая версия.\n\nМоду нужна английская версия 1.0.0.1051, это самая первая игра 2009 года. Game of the Year из Steam и EA App не подходит. Ещё так бывает, если PlantsVsZombies.exe изменён другим модом."
		}
		if quiet {
			fmt.Println(msg)
			os.Exit(2)
		}
		switch box(msg+"\n\n«Да»: открыть страницу о нужной версии.\n«Нет»: выбрать другую папку.", 0x33) {
		case 6:
			openHelp()
			return
		case 7:
		default:
			return
		}
		src = ""
	}
	home, _ := os.UserHomeDir()
	dst, update := plan(src, home)
	if !quiet {
		q := "Мод встанет в отдельную папку:\n\n" + dst + "\n\nОригинальная игра не изменится. Начать?"
		if update {
			q = "Мод уже стоит здесь:\n\n" + dst + "\n\nОбновить до версии " + Version + "? Сохранения останутся."
		}
		if box(q, 0x21) != 1 {
			return
		}
	}
	n := 0
	err := install(modData, exe, src, dst, update, func(s string) {
		n++
		if n%10 == 1 {
			r := []rune(s)
			if len(r) > 50 {
				r = r[len(r)-50:]
			}
			fmt.Printf("\r  Файлов: %-5d %-52s", n, string(r))
		}
	})
	fmt.Printf("\r  Файлов: %-5d %-52s\n", n, "готово")
	if err != nil {
		msg := "Не получилось установить:\n\n" + err.Error() + "\n\nЗакрой игру, если она запущена, и попробуй ещё раз."
		if strings.Contains(strings.ToLower(err.Error()), "space") {
			msg = "На диске не хватает места.\n\n" + err.Error()
		}
		box(msg, 0x10)
		os.Exit(1)
	}
	if quiet {
		fmt.Println(dst)
		return
	}
	if box("Готово! Мод лежит здесь:\n\n"+dst+"\n\nСделать ярлык на рабочем столе?", 0x24) == 6 {
		if shortcut(dst) != nil {
			box("Ярлык не создался. Запускай «"+ModExe+"» из папки мода.", 0x30)
		}
	}
	if box("Запустить игру сейчас?", 0x24) == 6 {
		c := exec.Command(filepath.Join(dst, ModExe))
		c.Dir = dst
		if c.Start() != nil {
			box("Игра не запустилась. Открой «"+ModExe+"» из папки мода сам.", 0x30)
		}
	}
}
