#!/usr/bin/env python3
"""Write the texture network's weights as the port reads them. Needed only when the network changes.

    uv run --no-project --with torch --with numpy python tools/export_picture_network.py realesr-general-wdn-x4v3.pth \\
        thirdparty/pcsx2/bin/resources/avpe/picture-network.dat

The weights are Real-ESRGAN's (BSD 3-Clause), from https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0:
33 convolutions with their slopes and a last one, each as weights (outputs, inputs, 3, 3), bias and slopes, in half floats.
"""

import sys
from pathlib import Path

import numpy as np
import torch


def main() -> int:
    source, target = (Path(argument) for argument in sys.argv[1:3])
    params = torch.load(source, weights_only=True, map_location="cpu")["params"]
    order = [name for index in range(67) for name in (f"body.{index}.weight", f"body.{index}.bias") if name in params]
    if set(order) != set(params):
        print("not the expected network", file=sys.stderr)
        return 1
    target.write_bytes(b"".join(params[name].numpy().astype("<f2").tobytes() for name in order))
    print(target, target.stat().st_size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
