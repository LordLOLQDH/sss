import os,sys,tempfile,unittest
from pathlib import Path
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sss_main
from sss_main import inspect,sha256
def make(d,name,data):
    p=Path(d)/name;p.write_bytes(data if isinstance(data,bytes) else data.encode());return p
class CoreTests(unittest.TestCase):
    def test_hash(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(sha256(make(d,"a.txt","hello")),"2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824")
    def test_safe_text_low(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(inspect(make(d,"plain.txt","ordinary notes"))["risk"],"Low")
    def test_harmless_script_is_low(self):
        with tempfile.TemporaryDirectory() as d:
            r=inspect(make(d,"demo.ps1","Write-Output 'hello'"))
            self.assertEqual(r["risk"],"Low");self.assertTrue(r["reasons"])
    def test_single_weak_rule_is_review(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(inspect(make(d,"x.py","eval(input())"))["risk"],"Review")
    def test_encoded_powershell_is_critical(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(inspect(make(d,"x.ps1","powershell -NoP -enc SQBFAFgA"))["risk"],"Critical")
    def test_double_extension_is_critical(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(inspect(make(d,"rechnung.pdf.exe",b"MZ\x90\x00"))["risk"],"Critical")
    def test_disguised_executable_is_critical(self):
        with tempfile.TemporaryDirectory() as d:
            r=inspect(make(d,"foto.jpg",b"MZ\x90\x00rest"))
            self.assertEqual(r["risk"],"Critical")
    def test_empty_demo_exe_not_flagged(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(inspect(make(d,"07_probe.exe",b""))["risk"],"Low")
    def test_size_limit(self):
        with tempfile.TemporaryDirectory() as d:
            p=make(d,"big.bin",b"0"*2048)
            self.assertEqual(inspect(p,max_mb=0)["risk"],"Info")
if __name__=="__main__":unittest.main()
