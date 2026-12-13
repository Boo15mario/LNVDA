"""NVDA started beside the GTK fixture for tests of NVDA's own windows, with the session configuration
or a variant of it, and what those tests check once it has exited."""

import time
from pathlib import Path

import desktopSession
import harness
from desktopSession import DesktopSession

SESSION_CONFIG = harness.HERE / "fixtures" / "sessionConfig" / "nvda.ini"
#: Seconds from starting NVDA to its first words; a start under the rig takes about three.
STARTUP_BOUND = 60.0
#: Seconds NVDA has to exit once its exit dialog is answered.
EXIT_BOUND = 10.0

GTK = ("gtkFixture", "Fixture window")
AT_START = ("Fixture window", "Press me button Does nothing Alt plus P")


def sessionConfig(
	directory: Path, *, replace: dict[str, str] | None = None, drop: tuple[str, ...] = ()
) -> Path:
	"""The session configuration with each line that starts with a key of replace replaced by its value,
	and each line that starts with an entry of drop left out."""
	lines = []
	for line in SESSION_CONFIG.read_text(encoding="utf-8").splitlines():
		stripped = line.strip()
		if any(stripped.startswith(prefix) for prefix in drop):
			continue
		for prefix, replacement in (replace or {}).items():
			if stripped.startswith(prefix):
				line = line[: len(line) - len(line.lstrip())] + replacement
		lines.append(line)
	directory.mkdir(parents=True, exist_ok=True)
	path = directory / "nvda.ini"
	path.write_text("\n".join(lines) + "\n", encoding="utf-8")
	return path


def start(desktop: DesktopSession, config: Path, env: dict[str, str] | None = None) -> harness.Launch:
	app = desktop.startApp(desktop.fixture(GTK[0]), title=GTK[1])
	# On the accessibility desktop before it has presented itself and has the keyboard.
	assert app.stdout.readline() == "ready\n"
	desktopSession.activate(GTK[1])
	return desktop.startNVDA(config, env=env)


def step(desktop: DesktopSession, chord: str, *expected: str, timeout: float = 5) -> int:
	"""Press chord and wait for expected, in order; return the mark taken before the key."""
	mark = desktop.mark()
	desktop.press(chord)
	desktop.expect(*expected, since=mark, timeout=timeout)
	return mark


def savedConfig(nvda: harness.Launch) -> str:
	return (nvda.directory / "config" / "nvda.ini").read_text(encoding="utf-8")


def waitForLog(nvda: harness.Launch, text: str, timeout: float = 10) -> None:
	deadline = time.monotonic() + timeout
	while text not in nvda.text("nvda.log"):
		assert time.monotonic() < deadline, f"the log never said {text!r}\n{nvda.describe()}"
		time.sleep(0.1)


def assertExitedCleanly(nvda: harness.Launch) -> None:
	assert nvda.process.returncode == 0, nvda.describe()
	nvda.assertClean(logNames=("nvda.log",))
	# wxPython's deprecations are logged as warnings, which the clean check lets through: the Speech
	# panel's speech modes list was set through a property wxPython has deprecated.
	assert "wxPyDeprecationWarning" not in nvda.text("nvda.log"), nvda.text("nvda.log")[-4000:]
	# The harness allows this report, which a person starting NVDA from a terminal used to see.
	assert "AutoSettings.__del__" not in nvda.text("stderr.txt"), nvda.text("stderr.txt")
