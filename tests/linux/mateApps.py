"""MATE's programs on a rig desktop under marco: Linda's session configuration, a desktop for each test,
folders of files to open, and Pluma started on some of them with the keyboard."""

from collections.abc import Iterator
from pathlib import Path

import desktopSession
import harness
import pytest
from desktopSession import DesktopSession

SESSION_CONFIG = harness.HERE / "fixtures" / "sessionConfig" / "nvda.ini"
#: Seconds to wait for a window a program opens.
WINDOW_TIMEOUT = 30.0


@pytest.fixture
def desktop(tmp_path: Path) -> Iterator[DesktopSession]:
	with DesktopSession(tmp_path / "desktop") as session:
		yield session


def makeFolder(path: Path, *files: str) -> Path:
	path.mkdir(parents=True, exist_ok=True)
	for name in files:
		if name.endswith("/"):
			(path / name).mkdir()
		else:
			(path / name).write_text("hello\n")
	return path


def startPluma(desktop: DesktopSession, *paths: Path) -> str:
	"""Start Pluma on paths and give it the keyboard; return its window's title."""
	title = f"{paths[0].name} (~/{paths[0].parent.relative_to(Path.home())}) - Pluma"
	desktop.startApp(["pluma", *map(str, paths)], title=title, timeout=WINDOW_TIMEOUT)
	desktopSession.activate(title)
	return title
