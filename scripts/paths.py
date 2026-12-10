import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK=os.environ.get("WORK",os.path.join(ROOT,"work"))
