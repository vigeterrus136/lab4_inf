import sys
sys.path.append("..")

from ini import Ini as ini
import hcl as hcl


def parse(string):
    obj = hcl.loads(string)
    return ini.dump(obj)


if __name__ == "__main__":
    base = __file__.replace("\\", "/").rsplit("/", 1)[0]

    input_file = base + "/../data/in.hcl"
    output_file = base + "/../data/out-dop1.ini"

    string = open(input_file, "r", encoding="utf-8").read()
    open(output_file, "w", encoding="utf-8").write(parse(string))

    print("dop1.main complete!")