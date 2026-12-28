import json, os, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

class TermStyleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["TERMSTYLE_HOME"] = self.tmp.name
        # pre-existing originals to verify backup/restore
        td = Path(self.tmp.name) / ".termux"; td.mkdir(parents=True)
        (td / "colors.properties").write_text("background: #000000\n")
        (td / "font.ttf").write_bytes(b"ORIGINALFONT")

    def tearDown(self):
        os.environ.pop("TERMSTYLE_HOME", None)
        self.tmp.cleanup()

    def test_theme_count_and_validity(self):
        from termstyle.themes import THEMES, validate_theme
        self.assertGreaterEqual(len(THEMES), 40)
        for t in THEMES.values():
            self.assertEqual(validate_theme(t), [], t["name"])
            self.assertIn(t["mode"], ("dark", "light"))
        modes = {t["mode"] for t in THEMES.values()}
        self.assertEqual(modes, {"dark", "light"})

    def test_apply_and_restore(self):
        from termstyle import core
        from termstyle.themes import get_theme
        core.apply_theme(get_theme("dracula"))
        content = (core.termux_dir() / "colors.properties").read_text()
        self.assertIn("background: #282a36", content)
        self.assertIn("color15:", content)
        self.assertEqual(core.load_state()["theme"], "Dracula")
        core.restore_originals()
        self.assertEqual((core.termux_dir() / "colors.properties").read_text(),
                         "background: #000000\n")
        self.assertEqual((core.termux_dir() / "font.ttf").read_bytes(), b"ORIGINALFONT")

    def test_cli_flow(self):
        from termstyle.cli import main
        self.assertEqual(main(["list", "--dark"]), 0)
        self.assertEqual(main(["list", "nord"]), 0)
        self.assertEqual(main(["apply", "Tokyo Night"]), 0)
        self.assertEqual(main(["preview", "nord"]), 0)
        self.assertEqual(main(["random", "--light"]), 0)
        self.assertEqual(main(["favorite", "nord"]), 0)
        self.assertEqual(main(["current"]), 0)
        self.assertEqual(main(["doctor"]), 0)
        self.assertEqual(main(["fonts"]), 0)
        self.assertEqual(main(["apply", "no-such-theme"]), 1)

    def test_export_import_create(self):
        from termstyle.cli import main, find_theme
        out = Path(self.tmp.name) / "nord.json"
        self.assertEqual(main(["export", "nord", "-o", str(out)]), 0)
        data = json.loads(out.read_text()); data["name"] = "My Nord"
        out.write_text(json.dumps(data))
        self.assertEqual(main(["import", str(out)]), 0)
        self.assertIsNotNone(find_theme("My Nord"))
        self.assertEqual(main(["create", "Sunset Custom", "#1a0f14", "#ffe8d6",
                               "#ff7b54", "#ff7b54", "#ffb26b", "#ffd56b",
                               "#939b62", "#6ec1e4", "#c77dff", "#4cc9f0"]), 0)
        self.assertIsNotNone(find_theme("Sunset Custom"))
        self.assertEqual(main(["apply", "Sunset Custom"]), 0)

    def test_font_manifest(self):
        from termstyle.fonts import FONTS, get_font
        self.assertGreaterEqual(len(FONTS), 10)
        self.assertEqual(get_font("hack")["name"], "Hack")
        self.assertEqual(get_font("Fira Code")["name"], "Fira-Code")
        self.assertIsNone(get_font("nope-font-xyz"))
        for f in FONTS:
            self.assertTrue(f["url"].startswith("https://"))

    def test_invalid_theme_rejected(self):
        from termstyle.themes import validate_theme, theme_from_palette
        self.assertTrue(validate_theme({"name": "x"}))
        with self.assertRaises(ValueError):
            theme_from_palette("bad", ["red", "#000000", "#ffffff", "#111111"])

if __name__ == "__main__":
    unittest.main()

class TermStyleV2Test(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        os.environ["TERMSTYLE_HOME"] = self.tmp.name
        td = Path(self.tmp.name) / ".termux"; td.mkdir(parents=True)
        (td / "colors.properties").write_text("background: #000000\n")
        (td / "termux.properties").write_text("# mine\nextra-keys = [['ESC']]\n")
        (Path(self.tmp.name) / ".bashrc").write_text("export FOO=1\n")

    def tearDown(self):
        os.environ.pop("TERMSTYLE_HOME", None); self.tmp.cleanup()

    def test_80_plus_themes(self):
        from termstyle.themes import THEMES, validate_theme
        self.assertGreaterEqual(len(THEMES), 80)
        for t in THEMES.values():
            self.assertEqual(validate_theme(t), [], t["name"])

    def test_bundled_fonts_offline(self):
        from termstyle import core
        from termstyle.fonts import FONTS
        bundled = [f for f in FONTS if core.bundled_font_path(f)]
        self.assertGreaterEqual(len(bundled), 20)
        from termstyle.cli import main
        self.assertEqual(main(["font", "hack"]), 0)
        self.assertTrue((core.termux_dir() / "font.ttf").stat().st_size > 10000)

    def test_prompt_apply_idempotent_and_remove(self):
        from termstyle.cli import main
        self.assertEqual(main(["prompt", "list"]), 0)
        self.assertEqual(main(["prompt", "powerline"]), 0)
        self.assertEqual(main(["prompt", "minimal"]), 0)
        rc = (Path(self.tmp.name) / ".bashrc").read_text()
        self.assertEqual(rc.count("termstyle prompt >>>"), 1)
        self.assertIn("export FOO=1", rc)
        self.assertIn("❯", rc)
        self.assertTrue((Path(self.tmp.name) / ".bashrc.termstyle.bak").exists())
        self.assertEqual(main(["prompt", "remove"]), 0)
        self.assertNotIn("termstyle prompt", (Path(self.tmp.name) / ".bashrc").read_text())
        self.assertEqual(main(["prompt", "hacker", "--shell", "zsh"]), 0)
        self.assertIn("PROMPT=", (Path(self.tmp.name) / ".zshrc").read_text())

    def test_cursor_and_extra_keys_preserve_other_lines(self):
        from termstyle.cli import main
        from termstyle import core
        self.assertEqual(main(["cursor", "blinking-bar"]), 0)
        self.assertEqual(main(["keys", "developer"]), 0)
        props = (core.termux_dir() / "termux.properties").read_text()
        self.assertIn("# mine", props)
        self.assertIn("terminal-cursor-style = bar", props)
        self.assertIn("terminal-cursor-blink-rate = 500", props)
        self.assertEqual(props.count("extra-keys ="), 1)
        self.assertIn("'{'", props)
        core.restore_originals()
        self.assertIn("[['ESC']]", (core.termux_dir() / "termux.properties").read_text())

    def test_numbered_menu_flow(self):
        from termstyle.tui import numbered_menu
        from termstyle import core
        inputs = iter(["1", "1", "3", "7", "nord", "1", "8", "0"])
        out = []
        rc = numbered_menu(input_fn=lambda prompt="": next(inputs),
                           print_fn=lambda *a: out.append(" ".join(str(x) for x in a)))
        self.assertEqual(rc, 0)
        self.assertTrue(any("TermStyle Pro" in line for line in out))
