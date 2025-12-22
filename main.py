import sys
sys.path.append("..")

import hcl

def parse(string):
    return hcl.loads(string)

def dir():
    p = __file__.replace("\\", "/")
    return p.rsplit("/", 1)[0] if "/" in p else "."


if __name__ == "__main__":
    base = dir()

    input_file = base + "/../data/in.hcl"
    output_file = base + "/../data/out.obj.txt"
    text = open(input_file, "r", encoding="utf-8").read()
    obj = hcl.loads(text)
    open(output_file, "w", encoding="utf-8").write(repr(obj))

    print("task0.main complete!")