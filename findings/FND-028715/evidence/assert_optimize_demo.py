# My own code: demonstrates that python -O removes asserts and execution continues to the write.
import sys
wrote = []
def fake_verify(): return False          # stand-in for a signature that FAILS verification
assert fake_verify(), "would abort in normal mode"   # stripped under -O
wrote.append("vectors.json written")      # stand-in for write_text(...)
print(f"__debug__={__debug__}  asserts_active={sys.flags.optimize==0}  result={wrote}")
