import sys
sys.path.append("..")

import os
import time
from main import parse as parse_task0
from dop1 import parse as parse_dop1
from dop2 import parse as parse_dop2
from dop3 import parse as parse_dop3


def benchmark(function, src):
    start_time = time.time()
    for _ in range(100):
        function(src)
    print("--- %s seconds ---" % (time.time() - start_time))


if __name__ == "__main__":
    input_file = os.path.join(os.path.dirname(__file__), "../data/in.hcl")
    string = open(input_file, "r", encoding="utf-8").read()

    print("> task0...")
    benchmark(parse_task0, string)

    print("> dop1...")
    benchmark(parse_dop1, string)

    print("> dop2...")
    benchmark(parse_dop2, string)

    print("> dop3...")
    benchmark(parse_dop3, string)