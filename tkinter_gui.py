"""Launch the original Tkinter dashboard kept in the Tkinter Gui file."""
from pathlib import Path
import runpy


if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).with_name("Tkinter Gui")),
                   run_name="__main__")
