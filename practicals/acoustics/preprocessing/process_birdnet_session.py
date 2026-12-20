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

The script should be run using an array job: the array index (0-based, site folders
sorted by name) picks one site folder, and all the WAV files in its Data folder are
processed.

The file is based on process_birdnet_no_parallel.py but has been substantially modified
following refactoring and comments from Rhys Preston-Allen and Jared De Silva. The main
differences and rationale for the changes are:

* One prediction session for the whole site. Each model.predict() call starts new
  worker processes and each worker loads the model, so calling it once per file pays
  that start-up cost for every file. A session starts its workers once and they keep
  the model loaded.
* Explicitly sets one worker per core of the job. If `n_workers` is left unset, birdnet
  sizes the worker count from the physical cores of the whole node and the memory it can
  see, not the cores PBS gave the job: in a 1-core job it started dozens of workers, all
  on that one core, for every file.
* Uses the "tf" backend, which runs one thread per worker. The "onnx" backend (the
  default for BirdNET 3.0) gives each worker a share of the node's cores as threads,
  which oversubscribes a job that has only part of a node.
* Files are passed to the session in chunks and results are saved after each chunk.
  birdnet stops a whole run on a file whose audio cannot be decoded, without naming
  the file, so a chunk that fails is re-run one file at a time and the damaged file is
  logged and skipped.

Needs birdnet 1.6 or later (1.6 made the tf backend 2-3 times faster for BirdNET 3.0).
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from importlib.metadata import version
from pathlib import Path

from typing import Literal
import birdnet
import pandas as pd


def get_n_cores() -> int:
    """Get a number of cores to allocate to workers."""

    # Look for explicit job CPU allocation by PBS Pro queuing
    if os.environ.get("NCPUS"):
        return int(os.environ["NCPUS"])

    try:
        # Preferred on Linux systems, not available on Darwin
        return len(os.sched_getaffinity(0))
    except AttributeError:
        # This is the total count not the number available, so not the same thing
        return os.cpu_count()


@dataclass
class SiteProcessing:
    """Dataclass to handle directory tracking.

    An initial set of files are loaded into `todo`. The `get_next` method returns chunks
    of files to process:

    * If the batch is successfully processed, these should be added to the `processed`
      list using `add_processed`.
    * If the batch is not successfully processed then `set_failed_batch` should be used
      to set these files as having triggered a failure.

    While any files are in the failed batch list, `get_next` processes files one at a
    time in order to identify specific failures.

    * As before, successful processing should be added to the processed list using
      `add_processed`.
    * Failures should be added to the `unprocessable` list using `add_unprocessable`. If
      `add_unprocessable` is called too many times in a row (set by
      max_sequential_failures) then it is likely to be a wider problem with the job
      rather than file specific problems and the object will raise a RuntimeError.
    """

    todo: list[str]
    unprocessable: list[str] = field(default_factory=list)
    failed_batch: list[str] = field(default_factory=list)
    processed: list[str] = field(default_factory=list)
    batch_size: int = 100
    max_sequential_failures: int = 10
    n_sequential_failures: int = field(init=False)

    def __post_init__(self) -> None:
        self.n_sequential_failures = 0

    def get_next(self) -> list[str]:
        """Get the next batch of files or singleton file from a failed batch."""
        if self.failed_batch:
            return [self.failed_batch.pop(0)]

        batch, self.todo = self.todo[: self.batch_size], self.todo[self.batch_size :]
        return batch

    def to_json(self, outfile) -> None:
        """Export the processing data to a JSON file."""
        with open(outfile, "w") as file_io:
            data = asdict(self)
            data.pop("n_sequential_failures")
            json.dump(data, file_io)

    @classmethod
    def from_json(cls, infile) -> SiteProcessing:
        """Create an instance from an existing processing JSON file."""
        with open(infile, "r") as file_io:
            return SiteProcessing(**json.load(file_io))

    def set_failed_batch(self, files: list[str]) -> None:
        """Populate the failed batch attribute.

        This well set a list of files that caused model.predict_session() to crash and
        which should be rerun individually to isolate problem files.
        """
        self.failed_batch = files

    def add_processed(self, files: list[str]) -> None:
        """Add processed files to the processing history."""
        self.processed.extend(files)
        self.n_sequential_failures = 0

    def add_unprocessable(self, files: list[str], count_failures: bool = True) -> None:
        """Add unprocessable files to the processing history.

        This method tracks sequential failures and raises a RuntimeError when too many
        files fail processing in a row. This can be suppressed to add files from the
        BirdNet results `unprocessable_inputs` attribute, which have already been
        handled elegantly.
        """
        self.unprocessable.extend(files)

        if count_failures:
            self.n_sequential_failures += 1
            if self.n_sequential_failures > self.max_sequential_failures:
                raise RuntimeError("Too many sequential file failures.")

    @property
    def count(self) -> int:
        return len(self.todo) + len(self.failed_batch)

    @property
    def complete(self) -> bool:
        return not (self.failed_batch or self.todo)


def analyse_directory(
    directory: Path,
    outdir: Path,
    site: str,
    model: Literal["2.4", "3.0", "perch"] = "3.0",
    batch_size: int = 100,
    top_k: int | None = 10,
    min_confidence: float = 0.1,
):
    """Run BirdNET predictions on a directory of WAV files.

    The function identifies all the WAV files in the provided directory and then
    processes them using BirdNET. The `predict_session` method is used to work with a
    single loaded model instance and `n_workers` is set explicitly to match the number
    of available cores.

    The method outputs the following to the `outdir` directory:

    * results.csv: A CSV file containing the model predictions
    * processing.json: A JSON file containing processing details of the files.
    * session_logs/: A directory containing session logs from predict_session.

    The function can be re-run on a partially analyzed directory - if the
    processing.json file already exists in the output directory then it will be used to
    pick up where a previous job left off. This allows crashes or stopped processes to
    recover without repeating work.

    Args:
        directory: The directory containing the WAV files
        outdir: The output directory for predictions and processing files
        site: A string used to label output files and to identify the directory in
            the output CSV.
        model: String selecting the model to run.
        batch_size: The number of files to pass to each prediction session
        top_k: The Birdnet predict `top_k` parameter setting the number of predictions
            kept per audio chunk
        min_confidence: The `min_confidence` parameter setting for the lowest accepted
            confidence for a prediction.
    """

    # Setup output files
    processing_file = outdir / f"{site}_processing.json"
    site_output_csv = outdir / f"{site}_results.csv"

    # Get processing details for the directory
    if processing_file.exists():
        processing = SiteProcessing.from_json(processing_file)
    else:
        # Get WAV files in the directory folder
        files = sorted(str(f) for f in directory.glob("*.wav"))
        processing = SiteProcessing(todo=files, batch_size=batch_size)
        processing.to_json(processing_file)

    # Get the model and cores and set any model specific prediction arguments
    n_workers = get_n_cores()

    match model:
        case "2.4":
            model_object = birdnet.load("acoustic", "2.4", "tf")
            predict_args = {}
        case "3.0":
            model_object = birdnet.load("acoustic", "3.0", "tf")
            predict_args = {}
        case "perch":
            model_object = birdnet.load_perch_v2()
            predict_args = {"apply_softmax": True}
            min_confidence = 0.01

    print(
        f"Processing {processing.count} files on {n_workers} cores "
        f"using Birdnet {version('birdnet')} with model {model}"
    )

    # Loop over the files in batches until all files processed. A session is reused
    # for successive batches and only recreated after a batch raises an exception.
    while not processing.complete:
        with model_object.predict_session(
            n_workers=n_workers,
            top_k=top_k,
            default_confidence_threshold=min_confidence,
            **predict_args,
        ) as session:
            while not processing.complete:
                batch = processing.get_next()

                try:
                    print(f"Batch started: {len(batch)} files.")
                    result = session.run(batch)
                except (RuntimeError, ValueError):
                    if len(batch) == 1:
                        print("Individual file failed.")
                        processing.add_unprocessable(batch)
                    else:
                        print("Batch failed - will process individually.")
                        processing.set_failed_batch(batch)

                    # Update processing state
                    processing.to_json(processing_file)

                    # Exit the inner loop to close this session and start a new one that
                    # recreates a fresh session context
                    break

                # Export results of successful run to CSV, appending after first run
                pred_df: pd.DataFrame = result.to_dataframe()
                pred_df["input"] = pred_df["input"].apply(lambda p: Path(p).name)
                pred_df.insert(0, "site", site)

                if not site_output_csv.exists():
                    pred_df.to_csv(site_output_csv, index=False, mode="w")
                else:
                    pred_df.to_csv(site_output_csv, index=False, mode="a", header=False)

                # Update processing record and save progress state
                processing.add_processed(batch)
                # Convert unprocessable numeric indices to file names
                unprocessable = [batch[idx] for idx in result.unprocessable_inputs]
                processing.add_unprocessable(unprocessable, count_failures=False)
                processing.to_json(processing_file)


if __name__ == "__main__":
    """Python syntax to define what happens when the script is run."""

    ROOT_DIRECTORY = Path("/rds/general/user/dorme/home/acoustics_2026")

    # Set some environment variables required by birdnet
    # One thread per process: the script starts one birdnet worker per core
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"

    # Use the model cache filled on the login node; never download from a compute node
    os.environ["BIRDNET_OFFLINE"] = "1"

    # Start birdnet's processes with spawn, as its guide for clusters advises
    os.environ["BIRDNET_START_METHOD"] = "spawn"

    # Get the site directories: only directories, so zipped archives are excluded
    sites = sorted(
        d
        for d in (ROOT_DIRECTORY / "sites").iterdir()
        if d.is_dir() and not d.name.startswith(".")
    )

    # Select the site directory for this subjob
    site_directory = sites[int(os.environ["PBS_ARRAY_INDEX"])]
    site_name = site_directory.name
    site_directory = site_directory / "Data"

    # Get the model job variable if passed in as e.g -v model=perch, defaulting to 3.0
    model = os.environ.get("MODEL", "3.0")

    # Create the output directory
    output_directory = ROOT_DIRECTORY / "outputs" / f"model_{model}" / site_name
    output_directory.mkdir(exist_ok=True, parents=True)

    # Set the TMPDIR environment variable to capture the birdnet session logs
    # birdnet writes a log for each session into TMPDIR and names it in any error. The
    # node's TMPDIR is deleted when the job ends, so keep the logs with the outputs.
    session_log_dir = output_directory / "session_logs"
    session_log_dir.mkdir(exist_ok=True, parents=True)
    os.environ["TMPDIR"] = str(session_log_dir)

    analyse_directory(
        directory=site_directory, outdir=output_directory, site=site_name, model=model
    )
