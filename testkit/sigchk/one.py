"""one job through pyrun/harness.py: job JSON on stdin, result JSON on stdout (testkit/sigchk/check.py runs many, each in its own process)"""
import sys, json
sys.path.insert(0, sys.argv[1])
import harness
job = json.load(sys.stdin)
print(json.dumps(harness.run(job), default=str))
