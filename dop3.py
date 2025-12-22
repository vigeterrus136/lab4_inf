import sys
sys.path.append("..")

import os
import hcl
from xml_serializer import to_xml


def parse(string):
    obj = hcl.loads(string)
    return to_xml(obj, root_tag="schedule")

if __name__ == "__main__":
    input_file = os.path.join(os.path.dirname(__file__), "../data/in.hcl")
    output_file = os.path.join(os.path.dirname(__file__), "../data/out-dop3.xml")

    string = open(input_file, "r", encoding="utf-8").read()
    open(output_file, "w", encoding="utf-8").write(parse(string))
    print("dop3.main complete!")