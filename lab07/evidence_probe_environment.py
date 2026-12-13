"""Print the reproducible environment used for lab 07."""
import platform
import sys

import fastapi
import httpx
import pydantic
import uvicorn


def main() -> int:
    print("python:", sys.version.replace("\n", " "))
    print("executable:", sys.executable)
    print("platform:", platform.platform())
    print("processor:", platform.processor())
    print("fastapi:", fastapi.__version__)
    print("uvicorn:", uvicorn.__version__)
    print("pydantic:", pydantic.VERSION)
    print("httpx:", httpx.__version__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
