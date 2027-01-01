package main

import (
	_ "embed"
	"encoding/binary"
	"errors"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"syscall"
	"unsafe"
)

//go:embed mod.dat
var modData []byte

//go:embed banner.bmp
var banner []byte

const helpURL = "https://stysoleg.github.io/pvz-overgrave/install.html#version"

var (
	user32, kernel32 = syscall.NewLazyDLL("user32.dll"), syscall.NewLazyDLL("kernel32.dll")
	shell32, ole32   = syscall.NewLazyDLL("shell32.dll"), syscall.NewLazyDLL("ole32.dll")
	gdi32, comctl32  = syscall.NewLazyDLL("gdi32.dll"), syscall.NewLazyDLL("comctl32.dll")
)

func call(d *syscall.LazyDLL, f string, a ...uintptr) uintptr {
	r, _, _ := d.NewProc(f).Call(a...)
	return r
}
func w(s string) uintptr { p, _ := syscall.UTF16PtrFromString(s); return uintptr(unsafe.Pointer(p)) }

const (
	idEdit = 100 + iota
	idBrowse
	idDesktop
	idLaunch
	idGo
	idRemove
	idHelp
	idLang
	wmStep = 0x8001
	wmDone = 0x8002
)

type app struct {
	win, font, bold, big, bg                                                          uintptr
	label, edit, browse, desktop, launch, status, bar, do, remove, help, lang, credit uintptr
	scale                                                                             int
	t                                                                                 *words
	src, dst, final                                                                   string
	exe                                                                               []byte
	update, working, finished                                                         bool
	total                                                                             int
	err                                                                               error
}

var a app

func px(n int) uintptr { return uintptr(n * a.scale / 96) }
func set(h uintptr, s string) {
	call(user32, "SetWindowTextW", h, w(strings.ReplaceAll(s, "\n", "\r\n")))
}
func enable(h uintptr, on bool) {
	v := uintptr(0)
	if on {
		v = 1
	}
	call(user32, "EnableWindow", h, v)
}
func show(h uintptr, on bool) {
	v := uintptr(0)
	if on {
		v = 5
	}
	call(user32, "ShowWindow", h, v)
}
func checked(h uintptr) bool { return call(user32, "SendMessageW", h, 0xF0, 0, 0) == 1 }
func msg(s string, flags uintptr) int {
	return int(call(user32, "MessageBoxW", a.win, w(s), w("PvZ: Overgrave"), flags))
}

func child(class, text string, style uintptr, x, y, cx, cy, id int, font uintptr) uintptr {
	h := call(user32, "CreateWindowExW", 0, w(class), w(text), 0x40000000|0x10000000|style, px(x), px(y), px(cx), px(cy), a.win, uintptr(id), call(kernel32, "GetModuleHandleW", 0), 0)
	call(user32, "SendMessageW", h, 0x30, font, 1)
	return h
}

func font(size, weight int) uintptr {
	return call(gdi32, "CreateFontW", uintptr(uint32(-int32(size*a.scale/96))), 0, 0, 0, uintptr(weight), 0, 0, 0, 1, 0, 0, 5, 0, w("Segoe UI"))
}

// look checks the chosen folder and says, in the window, what will happen.
func look(dir string) {
	a.exe, a.update, a.finished, a.src = nil, false, false, dir
	call(user32, "SendMessageW", a.edit, 0xC, 0, w(dir))
	set(a.do, a.t.install)
	show(a.bar, false)
	show(a.remove, false)
	enable(a.do, false)
	if dir == "" {
		set(a.status, a.t.needGame)
		return
	}
	exe, err := findOriginal(dir)
	if err != nil {
		if errors.Is(err, errVersion) {
			set(a.status, a.t.otherVersion)
		} else {
			set(a.status, a.t.notFound)
		}
		return
	}
	a.exe = exe
	home, _ := os.UserHomeDir()
	a.dst, a.update = plan(dir, home)
	show(a.remove, a.update)
	if a.update {
		set(a.do, a.t.update)
		old := installedVersion(a.dst)
		if old == Version {
			set(a.status, fmt.Sprintf(a.t.same, old))
		} else {
			if old == "" {
				old = "?"
			}
			set(a.status, fmt.Sprintf(a.t.willUpdate, old, Version))
		}
	} else {
		set(a.status, fmt.Sprintf(a.t.willInstall, a.dst))
	}
	enable(a.do, true)
}

func texts() {
	set(a.label, a.t.where)
	set(a.browse, a.t.browse)
	set(a.desktop, a.t.desktop)
	set(a.launch, a.t.launch)
	set(a.remove, a.t.remove)
	set(a.help, a.t.help)
	set(a.lang, a.t.lang)
}

func begin() {
	if a.finished {
		play()
		call(user32, "DestroyWindow", a.win)
		return
	}
	if busy(a.dst) {
		msg(a.t.running, 0x30)
		return
	}
	need := int64(60 << 20)
	if !a.update {
		need += folderSize(a.src)
	}
	root := a.dst
	for !exists(root) && filepath.Dir(root) != root {
		root = filepath.Dir(root)
	}
	var free uint64
	if call(kernel32, "GetDiskFreeSpaceExW", w(root), uintptr(unsafe.Pointer(&free)), 0, 0) != 0 && free < uint64(need) {
		msg(fmt.Sprintf(a.t.noSpace, need>>20), 0x30)
		return
	}
	for _, h := range []uintptr{a.do, a.browse, a.remove, a.desktop, a.launch, a.lang} {
		enable(h, false)
	}
	a.working = true
	show(a.bar, true)
	set(a.status, fmt.Sprintf(a.t.copying, 0))
	go func() {
		a.total = count(modData, a.exe, a.src, a.update)
		n, last := 0, -1
		a.err = install(modData, a.exe, a.src, a.dst, a.update, func(string) {
			n++
			if p := min(99, n*100/max(1, a.total)); p != last {
				last = p
				call(user32, "PostMessageW", a.win, wmStep, uintptr(p), 0)
			}
		})
		if a.err == nil && !a.update {
			a.err = mark(a.dst)
		}
		call(user32, "PostMessageW", a.win, wmDone, 0, 0)
	}()
}

func play() {
	c := exec.Command(filepath.Join(a.dst, ModExe))
	c.Dir = a.dst
	c.Start()
}

func shortcut(dir string) error {
	c := exec.Command("powershell", "-NoProfile", "-NonInteractive", "-Command",
		`$s=(New-Object -ComObject WScript.Shell).CreateShortcut([IO.Path]::Combine([Environment]::GetFolderPath('Desktop'),'PvZ Overgrave.lnk'));$s.TargetPath=$env:OVGR_DIR+'\PvZ Overgrave.exe';$s.WorkingDirectory=$env:OVGR_DIR;$s.Save()`)
	c.Env = append(os.Environ(), "OVGR_DIR="+dir)
	c.SysProcAttr = &syscall.SysProcAttr{HideWindow: true}
	return c.Run()
}

func finish() {
	a.working = false
	for _, h := range []uintptr{a.do, a.browse, a.desktop, a.launch, a.lang} {
		enable(h, true)
	}
	show(a.bar, false)
	if a.err != nil {
		e := a.err.Error()
		set(a.status, fmt.Sprintf(a.t.failed, e))
		enable(a.remove, true)
		return
	}
	a.finished = true
	enable(a.remove, true)
	show(a.remove, true)
	set(a.do, a.t.play)
	if a.update {
		set(a.status, fmt.Sprintf(a.t.updated, Version))
	} else {
		set(a.status, fmt.Sprintf(a.t.done, a.dst))
	}
	if checked(a.desktop) && shortcut(a.dst) != nil {
		set(a.status, a.t.noShortcut)
	}
	if checked(a.launch) {
		play()
		call(user32, "DestroyWindow", a.win)
	}
}

// recycle moves a folder to the Recycle Bin, so a mistake can be undone.
func recycle(dir string) bool {
	from := append(syscall.StringToUTF16(dir), 0)
	op := struct {
		hwnd  uintptr
		fn    uint32
		from  *uint16
		to    *uint16
		flags uint16
		abort int32
		names uintptr
		title *uint16
	}{fn: 3, from: &from[0], flags: 0x40 | 0x10 | 0x4 | 0x400}
	r := call(shell32, "SHFileOperationW", uintptr(unsafe.Pointer(&op)))
	runtime.KeepAlive(from)
	return r == 0 && op.abort == 0 && !exists(dir)
}

func uninstall() {
	if !removable(a.dst) {
		msg(a.t.notOurs, 0x40)
		return
	}
	if busy(a.dst) {
		msg(a.t.running, 0x30)
		return
	}
	if msg(fmt.Sprintf(a.t.askRemove, a.dst), 0x124) != 6 {
		return
	}
	if !recycle(a.dst) {
		msg(fmt.Sprintf(a.t.failed, a.dst), 0x10)
		return
	}
	look(guess())
	set(a.status, a.t.removed)
}

func pick() string {
	var name [260]uint16
	t, _ := syscall.UTF16PtrFromString(a.t.pick)
	bi := struct {
		owner, root, name, title uintptr
		flags                    uint32
		fn, param                uintptr
		image                    int32
	}{owner: a.win, name: uintptr(unsafe.Pointer(&name[0])), title: uintptr(unsafe.Pointer(t)), flags: 0x1 | 0x10 | 0x40 | 0x200}
	id := call(shell32, "SHBrowseForFolderW", uintptr(unsafe.Pointer(&bi)))
	runtime.KeepAlive(t)
	if id == 0 {
		return ""
	}
	buf := make([]uint16, 32768)
	call(shell32, "SHGetPathFromIDListEx", id, uintptr(unsafe.Pointer(&buf[0])), uintptr(len(buf)), 0)
	call(ole32, "CoTaskMemFree", id)
	return syscall.UTF16ToString(buf)
}

func guess() string {
	self, _ := os.Executable()
	d := filepath.Dir(self)
	c := []string{d}
	for _, q := range []string{d, filepath.Dir(d)} {
		if es, err := os.ReadDir(q); err == nil {
			for _, e := range es {
				if e.IsDir() && len(c) < 300 {
					c = append(c, filepath.Join(q, e.Name()))
				}
			}
		}
	}
	for _, r := range []string{os.Getenv("ProgramFiles(x86)"), os.Getenv("ProgramFiles")} {
		if r != "" {
			c = append(c, filepath.Join(r, "PopCap Games", "Plants vs. Zombies"), filepath.Join(r, "PopCap Games", "PlantsVsZombies"), filepath.Join(r, "Plants vs. Zombies"))
		}
	}
	best, wrong := "", ""
	for _, p := range c {
		if _, err := findOriginal(p); errors.Is(err, errVersion) && wrong == "" {
			wrong = p
		} else if err == nil {
			if exists(filepath.Join(p, ModExe)) {
				return p
			}
			if best == "" {
				best = p
			}
		}
	}
	if best == "" {
		return wrong // show why this copy does not fit instead of "not found"
	}
	return best
}

func paint(dc uintptr) {
	off := int(binary.LittleEndian.Uint32(banner[10:]))
	wd, ht := int(binary.LittleEndian.Uint32(banner[18:])), int(binary.LittleEndian.Uint32(banner[22:]))
	call(gdi32, "SetStretchBltMode", dc, 4)
	call(gdi32, "StretchDIBits", dc, 0, 0, px(wd), px(ht), 0, 0, uintptr(wd), uintptr(ht), uintptr(unsafe.Pointer(&banner[off])), uintptr(unsafe.Pointer(&banner[14])), 0, 0xCC0020)
}

func proc(h, m, wp, lp uintptr) uintptr {
	switch m {
	case 0xF: // WM_PAINT
		var ps [128]byte
		dc := call(user32, "BeginPaint", h, uintptr(unsafe.Pointer(&ps[0])))
		paint(dc)
		call(user32, "EndPaint", h, uintptr(unsafe.Pointer(&ps[0])))
		return 0
	case 0x138: // WM_CTLCOLORSTATIC
		call(gdi32, "SetBkColor", wp, 0xE1D6D3)
		call(gdi32, "SetTextColor", wp, 0x28181B)
		return a.bg
	case 0x111: // WM_COMMAND
		if wp>>16 != 0 {
			break
		}
		switch wp & 0xFFFF {
		case idBrowse:
			if p := pick(); p != "" {
				look(p)
			}
		case idGo:
			begin()
		case idRemove:
			uninstall()
		case idHelp:
			call(shell32, "ShellExecuteW", a.win, w("open"), w(helpURL), 0, 0, 1)
		case idLang:
			if a.t == &ru {
				a.t = &en
			} else {
				a.t = &ru
			}
			texts()
			look(a.src)
		}
		return 0
	case wmStep:
		call(user32, "SendMessageW", a.bar, 0x402, wp, 0)
		set(a.status, fmt.Sprintf(a.t.copying, int(wp)))
		return 0
	case wmDone:
		finish()
		return 0
	case 0x10: // WM_CLOSE
		if a.working {
			msg(a.t.askCancel, 0x40)
			return 0
		}
	case 0x2:
		call(user32, "PostQuitMessage", 0)
		return 0
	}
	return call(user32, "DefWindowProcW", h, m, wp, lp)
}

func quiet(src string) {
	exe, err := findOriginal(src)
	if err != nil {
		if errors.Is(err, errVersion) {
			fmt.Println(ru.otherVersion)
		} else {
			fmt.Println(ru.notFound)
		}
		os.Exit(2)
	}
	home, _ := os.UserHomeDir()
	dst, update := plan(src, home)
	total, n := count(modData, exe, src, update), 0
	err = install(modData, exe, src, dst, update, func(string) { n++ })
	if err == nil && !update {
		err = mark(dst)
	}
	if err != nil {
		fmt.Println(err)
		os.Exit(1)
	}
	fmt.Println("files", n, "of", total)
	fmt.Println(dst)
}

func main() {
	if len(os.Args) == 3 && os.Args[1] == "--quiet" {
		quiet(os.Args[2])
		return
	}
	runtime.LockOSThread()
	a.t = &en
	if l := call(kernel32, "GetUserDefaultUILanguage") & 0x3FF; l == 0x19 || l == 0x22 || l == 0x23 || l == 0x3F {
		a.t = &ru
	}
	if len(os.Args) == 2 && os.Args[1] == "--ru" {
		a.t = &ru
	}
	call(ole32, "OleInitialize", 0)
	ic := [2]uint32{8, 0x20}
	call(comctl32, "InitCommonControlsEx", uintptr(unsafe.Pointer(&ic)))
	dc := call(user32, "GetDC", 0)
	a.scale = int(call(gdi32, "GetDeviceCaps", dc, 88))
	call(user32, "ReleaseDC", 0, dc)
	if a.scale < 96 {
		a.scale = 96
	}
	inst := call(kernel32, "GetModuleHandleW", 0)
	a.bg = call(gdi32, "CreateSolidBrush", 0xE1D6D3)
	a.font, a.bold = font(15, 400), font(17, 600)
	cls := struct {
		size, style                        uint32
		proc                               uintptr
		cx, wx                             int32
		inst, icon, cursor, bg, menu, name uintptr
		small                              uintptr
	}{style: 3, proc: syscall.NewCallback(proc), inst: inst, icon: call(user32, "LoadIconW", inst, 1), cursor: call(user32, "LoadCursorW", 0, 32512), bg: a.bg, name: w("OvergraveSetup")}
	cls.size = uint32(unsafe.Sizeof(cls))
	call(user32, "RegisterClassExW", uintptr(unsafe.Pointer(&cls)))
	style := uintptr(0x00CA0000 | 0x02000000) // caption, system menu, minimise, clip children
	rc := [4]int32{0, 0, int32(px(620)), int32(px(448))}
	call(user32, "AdjustWindowRect", uintptr(unsafe.Pointer(&rc)), style, 0)
	cx, cy := uintptr(rc[2]-rc[0]), uintptr(rc[3]-rc[1])
	sx, sy := call(user32, "GetSystemMetrics", 0), call(user32, "GetSystemMetrics", 1)
	a.win = call(user32, "CreateWindowExW", 0x10000, w("OvergraveSetup"), w("PvZ: Overgrave "+Version), style, (sx-cx)/2, (sy-cy)/2, cx, cy, 0, 0, inst, 0)
	const tab = 0x10000
	a.label = child("STATIC", "", 0, 24, 168, 420, 20, 0, a.font)
	a.edit = child("EDIT", "", 0x800000|0x80|0x800|tab, 24, 192, 462, 26, idEdit, a.font)
	a.browse = child("BUTTON", "", tab, 496, 190, 100, 30, idBrowse, a.font)
	a.desktop = child("BUTTON", "", tab|3, 24, 232, 380, 24, idDesktop, a.font)
	a.launch = child("BUTTON", "", tab|3, 24, 258, 380, 24, idLaunch, a.font)
	a.status = child("STATIC", "", 0x80, 24, 296, 572, 64, 0, a.font)
	a.bar = child("msctls_progress32", "", 1, 24, 362, 572, 14, 0, a.font)
	a.do = child("BUTTON", "", tab|1, 426, 390, 170, 40, idGo, a.bold)
	a.help = child("BUTTON", "", tab, 24, 396, 190, 30, idHelp, a.font)
	a.remove = child("BUTTON", "", tab, 224, 396, 150, 30, idRemove, a.font)
	a.lang = child("BUTTON", "", tab, 496, 232, 100, 26, idLang, a.font)
	call(user32, "SendMessageW", a.desktop, 0xF1, 1, 0)
	texts()
	set(a.status, a.t.searching)
	show(a.win, true)
	call(user32, "UpdateWindow", a.win)
	look(guess())
	call(user32, "SetFocus", a.do)
	var m [64]byte
	for int32(call(user32, "GetMessageW", uintptr(unsafe.Pointer(&m[0])), 0, 0, 0)) > 0 {
		if call(user32, "IsDialogMessageW", a.win, uintptr(unsafe.Pointer(&m[0]))) == 0 {
			call(user32, "TranslateMessage", uintptr(unsafe.Pointer(&m[0])))
			call(user32, "DispatchMessageW", uintptr(unsafe.Pointer(&m[0])))
		}
	}
}
