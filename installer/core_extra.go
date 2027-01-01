package main

import (
	"os"
	"path/filepath"
	"strings"
)

// Marker is written only into folders this installer created, so that removal never touches anything else.
const Marker = "overgrave-install.txt"

func created(dir string) bool {
	return exists(filepath.Join(dir, Marker)) && exists(filepath.Join(dir, ModExe))
}

func mark(dir string) error {
	return os.WriteFile(filepath.Join(dir, Marker), []byte("PvZ: Overgrave "+Version+"\r\nThis folder was created by the Overgrave installer.\r\nEta papka sozdana ustanovshchikom Overgrave, on zhe umeet eyo udalit.\r\n"), 0o644)
}

// removable says whether a folder may be thrown away: made by us, and not a place where other things live.
func removable(dir string) bool {
	d := filepath.Clean(dir)
	return created(d) && filepath.Dir(d) != d && strings.HasPrefix(strings.ToLower(filepath.Base(d)), "pvz overgrave")
}

// installedVersion reads the version from the mod's readme ("" when unknown).
func installedVersion(dir string) string {
	b, err := os.ReadFile(filepath.Join(dir, "README.txt"))
	if err != nil {
		return ""
	}
	l := strings.SplitN(string(b), "\n", 2)[0]
	if i := strings.Index(l, "Overgrave "); i >= 0 {
		return strings.TrimSpace(strings.SplitN(l[i+len("Overgrave "):], ",", 2)[0])
	}
	return ""
}

// busy reports whether the mod is running (Windows keeps a running exe locked for writing).
func busy(dir string) bool {
	p := filepath.Join(dir, ModExe)
	if !exists(p) {
		return false
	}
	f, err := os.OpenFile(p, os.O_RDWR, 0)
	if err != nil {
		return true
	}
	f.Close()
	return false
}

func folderSize(dir string) (n int64) {
	filepath.WalkDir(dir, func(p string, d os.DirEntry, err error) error {
		if err != nil {
			return nil
		}
		if rel, _ := filepath.Rel(dir, p); rel != "." && skip(rel) {
			if d.IsDir() {
				return filepath.SkipDir
			}
			return nil
		}
		if i, e := d.Info(); e == nil && i.Mode().IsRegular() {
			n += i.Size()
		}
		return nil
	})
	return
}
