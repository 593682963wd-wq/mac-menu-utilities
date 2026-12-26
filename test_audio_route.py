"""Compile the route filter without starting a menu bar app or accessing audio."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(shutil.which("swiftc"), "Requires the Swift compiler")
class AudioRouteTests(unittest.TestCase):
    def compile_run(self, source: str) -> str:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "main.swift").write_text(source, encoding="utf-8")
            binary = root / "check"
            subprocess.run(["swiftc", "native/AudioRouteGuard.swift", root / "main.swift",
                            "-o", binary], check=True, timeout=90)
            return subprocess.check_output([binary], text=True, timeout=10).strip()

    def test_demo(self):
        self.assertEqual(self.compile_run(Path("examples/main.swift").read_text()),
                         "Check audio output at t=5s")

    def test_policy(self):
        source = """
        typealias Route = AudioRouteGuard.Route
        var policy = AudioRouteGuard()
        func see(_ r: Route, _ t: Double, _ id: Int = 1) -> Bool {
            policy.observe(r, session: id, at: t)
        }
        func burst(_ r: Route, _ t: Double) -> Bool {
            precondition(!see(r,t) && !see(r,t+1))
            return see(r,t+2)
        }
        for state in [Route.unknown, .busy, .changing, .preferred] {
            policy = AudioRouteGuard()
            precondition(!see(.speaker,0) && !see(.speaker,1) && !see(state,2))
            precondition(burst(.speaker,3))
        }
        policy = AudioRouteGuard()
        precondition(!see(.speaker,0) && !see(.speaker,0.1) && !see(.speaker,0.2))
        precondition(!see(.speaker,3,2) && !see(.speaker,4,2) && !see(.speaker,13,2))
        precondition(!see(.speaker,14,2) && !see(.speaker,14,2))
        precondition(!see(.speaker,15,2) && !see(.speaker,14,2))
        precondition(!see(.speaker,16,0) && !see(.speaker,.nan) && !see(.speaker,.infinity))
        precondition(burst(.speaker,20))
        precondition(!burst(.speaker,400))  // one suggestion for a continuing incident
        precondition(!burst(.preferred,410) && burst(.speaker,430))
        precondition(!burst(.preferred,440) && !burst(.speaker,900))
        precondition(burst(.speaker,3620))  // first suggestion leaves the rolling hour
        policy = AudioRouteGuard()
        precondition(burst(.speaker,0) && !burst(.preferred,10))
        precondition(!burst(.speaker,299) && see(.speaker,302))
        print("ok")
        """
        self.assertEqual(self.compile_run(source), "ok")
