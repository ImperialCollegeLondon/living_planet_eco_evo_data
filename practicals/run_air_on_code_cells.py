r"""Format R code cells in MyST notebook using air

This is a very basic script that scans a MyST notebook and looks for R code chunks
bracketed by "```{code-cell} R\n" and "```\n". It saves the code chunks out to temporary
files and runs air over the files and then exports a file replacing the code cell
contents with the air formatted outputs.
"""

import subprocess
import sys
import tempfile
from pathlib import Path


def run_air(file: Path):
    """Run air on a Myst markdown file.

    Args:
        file: Path to markdown file
    """

    # Load the source code
    with open(file) as md_file:
        markdown_source = md_file.readlines()

    # Detect start line of R code cells
    code_cell_start = [
        line_no
        for line_no, line in enumerate(markdown_source)
        if line.lower().startswith("```{code-cell} r")
    ]

    # Start compiling an output file where we can add newly formatted chunks to replace
    # the original source
    formatted = []
    non_code_start = 0

    for cell in code_cell_start:
        # For each code cell start, load the contents through until the end marker.
        chunk = []
        non_code_end = cell
        while True:
            cell += 1
            line = markdown_source[cell]

            if line == "```\n":
                break

            chunk.append(line)

        # Write the chunk to a temporary file, run air on it and read in the result
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "chunk.R"
            with open(path, "w") as chunk_file:
                chunk_file.writelines(chunk)

            # Run air:
            subprocess.run(["air", "format", path], check=True)

            with open(path, "r") as chunk_file:
                formatted_chunk = chunk_file.readlines()

        # Build the formatted version  - add the content before the code (including the
        # code cell marker) and then the formatted code chunk
        formatted.extend(markdown_source[non_code_start : (non_code_end + 1)])
        formatted.extend(formatted_chunk)
        non_code_start = cell

    # Add any trailing content after the last code cell
    formatted.extend(markdown_source[non_code_start:])

    # Write to file
    outfile = file.parent / (file.name.removesuffix(".md") + "_air" + ".md")
    with open(outfile, "w") as formatted_outfile:
        formatted_outfile.writelines(formatted)


if __name__ == "__main__":
    run_air(Path(sys.argv[1]))
