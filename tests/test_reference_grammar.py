import subprocess,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class ReferenceGrammarTest(unittest.TestCase):
 def test_selfcheck(self):
  r=subprocess.run([sys.executable,str(ROOT/"scripts"/"reference_grammar.py"),"--selfcheck"],cwd=str(ROOT),capture_output=True,text=True)
  self.assertEqual(r.returncode,0,r.stdout+r.stderr)
  self.assertIn("PASS reference_grammar selfcheck",r.stdout)
if __name__=="__main__": unittest.main()
