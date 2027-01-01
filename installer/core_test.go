package main

import (
	"os"
	"path/filepath"
	"testing"
)

func touch(t *testing.T, p string) {
	os.MkdirAll(filepath.Dir(p), 0o755)
	if err := os.WriteFile(p, []byte("x"), 0o644); err != nil {
		t.Fatal(err)
	}
}

func TestRemovable(t *testing.T) {
	d := t.TempDir()
	ours, copied, renamed := filepath.Join(d, "PvZ Overgrave 2"), filepath.Join(d, "PvZ Overgrave"), filepath.Join(d, "My games")
	touch(t, filepath.Join(ours, ModExe))
	mark(ours)
	touch(t, filepath.Join(copied, ModExe))
	touch(t, filepath.Join(renamed, ModExe))
	mark(renamed)
	for p, want := range map[string]bool{ours: true, copied: false, renamed: false, d: false, "/": false} {
		if removable(p) != want {
			t.Errorf("removable(%q) != %v", p, want)
		}
	}
}

func TestPlan(t *testing.T) {
	d := t.TempDir()
	game := filepath.Join(d, "Game")
	touch(t, filepath.Join(game, "PlantsVsZombies.exe"))
	touch(t, filepath.Join(d, "PvZ Overgrave", "something else.txt"))
	if dst, up := plan(game, d); up || dst != filepath.Join(d, "PvZ Overgrave 2") {
		t.Error("must not write into a strange folder:", dst, up)
	}
	touch(t, filepath.Join(d, "PvZ Overgrave 2", ModExe))
	if dst, up := plan(game, d); !up || dst != filepath.Join(d, "PvZ Overgrave 2") {
		t.Error("must update the existing mod:", dst, up)
	}
	if !skip(Marker) || !skip("userdata/a") || skip("images/a.png") {
		t.Error("skip")
	}
}
