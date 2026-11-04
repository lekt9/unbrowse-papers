"""tools/paper.py: a paper's placeholders are filled from protocol/params.toml and written as .md and .html."""
import contextlib
import importlib.util
import io
import pathlib
import tempfile
import unittest

TOOLS = pathlib.Path(__file__).resolve().parent.parent

try:
    import markdown  # noqa: F401
    HAVE_MARKDOWN = True
except ImportError:
    HAVE_MARKDOWN = False


@unittest.skipUnless(HAVE_MARKDOWN, "markdown not installed (uv run --with markdown python -I -m unittest ...)")
class Build(unittest.TestCase):
    def test_build_fills_and_writes_both_files(self):
        spec = importlib.util.spec_from_file_location("paper", TOOLS / "paper.py")
        paper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(paper)
        P = paper.protocol.load()
        with tempfile.TemporaryDirectory() as d:
            src = pathlib.Path(d) / "note.md"
            src.write_text("# A note\n\nThe burn is {{fees.burn}}.\n")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                paper.build(str(src))
            md = (pathlib.Path(d) / "build" / "note.md").read_text()
            html = (pathlib.Path(d) / "build" / "note.html").read_text()
        filled = paper.protocol.fmt(P, "fees.burn")
        self.assertEqual(md, f"# A note\n\nThe burn is {filled}.\n")
        self.assertIn("<title>A note</title>", html)
        self.assertIn(f"The burn is {filled}.", html)
        self.assertIn("1 parameters from protocol/params.toml", out.getvalue())


if __name__ == "__main__":
    unittest.main()
