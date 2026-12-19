"""This script uses the Python birdnet package to process all the WAV files in a site
folder. The directory structure needs to be structured as:

       ── root
       │   ├── sites
       │   │   ├── site_name
       │   │   │   ├── Data
       │   │   │   │   ├── 20240802_054502.wav
       │   │   │   │   ├── 20240802_055002.wav
       │   ...
       ── outputs # created as needed
       ── script_files etc

Each `site_name` directory is basically the contents of the data downloaded from the
song meters. The script is then expecting to be run in an array job and will use the
array index to pick up one of the site folders and process all the files in the
folder.

This script uses birdnet directly rather than the batch tools provided in
birdnet-analyzer because of problems with running birdnet-analyzer on the nodes.
"""

import os
from pathlib import Path

import birdnet

ROOT_DIRECTORY = Path("/rds/general/user/dorme/home/acoustics_2026")


def analyse_directory():
    """Run birdnet on an array subjob directory.

    This function runs a birdnet model on a site directory selected by the
    PBS_ARRAY_INDEX value and then compiles the file by file identifications into a
    single site CSV file. It is structured as a function rather than a script to be
    compatible with the spawn process for using multiple threads.
    """

    # Path handling
    output_directory = ROOT_DIRECTORY / "outputs/birdnet"
    output_directory.mkdir(exist_ok=True, parents=True)

    # Get the site directories - the sites directory may also have zipped archives so
    # exclude those
    sites = sorted(
        d for d in (ROOT_DIRECTORY / "sites").glob("*") if not str(d).endswith(".zip")
    )

    # Get the path to the WAV file directory for this site, expecting
    array_index = int(os.getenv("PBS_ARRAY_INDEX"))
    site_directory = sites[array_index]
    site_name = site_directory.name

    # Get the list of files to process
    files = list((site_directory / "Data").glob("*.wav"))

    model = birdnet.load("acoustic", "2.4", "tf")

    predictions_output = output_directory / f"{site_name}_predictions.csv"
    processed_output = output_directory / f"{site_name}_processed.csv"

    mode = "w"

    for file in files:
        print(file.name)
        predictions = model.predict(file)
        predictions_df = predictions.to_dataframe()
        predictions_df["input"] = predictions_df["input"].apply(lambda p: Path(p).name)
        predictions_df.insert(0, "site", site_name)

        with open(predictions_output, mode) as outf:
            predictions_df.to_csv(outf, index=False, header=mode == "w")

        with open(processed_output, mode) as outf:
            outf.write(f"{file.name}\n")

        mode = "a"


if __name__ == "__main__":
    """Python syntax to define what happens when the script is run."""
    analyse_directory()
