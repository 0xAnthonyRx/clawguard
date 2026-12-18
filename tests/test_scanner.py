import sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scanner"))
from scanner import scan

class ScannerTests(unittest.TestCase):
    def scan_code(self, code):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "sample.py").write_text(code)
            return scan(Path(tmp))

    def test_hardcoded_secret_is_critical(self):
        findings = self.scan_code('password = "hunter2hunter2"\n')
        self.assertEqual(findings[0]["rule"], "CG001")
        self.assertEqual(findings[0]["severity"], "critical")

    def test_private_key_detected(self):
        findings = self.scan_code("-----BEGIN RSA PRIVATE KEY-----\n")
        self.assertEqual(findings[0]["rule"], "CG003")

    def test_env_secret_is_clean(self):
        findings = self.scan_code('import os\nAPI_KEY = os.environ["API_KEY"]\n')
        self.assertEqual(findings, [])

    def test_parameterized_query_is_clean(self):
        code = 'conn.execute("SELECT * FROM users WHERE name = ?", (name,))\n'
        self.assertEqual(self.scan_code(code), [])

    def test_shell_true_detected(self):
        findings = self.scan_code('subprocess.run(cmd, shell=True)\n')
        self.assertEqual(findings[0]["rule"], "CG006")

if __name__ == "__main__":
    unittest.main()
