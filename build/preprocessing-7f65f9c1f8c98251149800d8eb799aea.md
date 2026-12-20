---
authors:
- name: David Orme
jupytext:
  formats: md:myst
  text_representation:
    extension: .md
    format_name: myst
    format_version: 0.13
    jupytext_version: 1.18.1
---

# Bulk processing acoustic data

Acoustic recorders generate a _huge_ amount of data and processing it all can be a
significant computing task. As an example, the recorders deployed in the field for this
module in 2026 generated:

* ~60,000 `.WAV` files across 13 sampled sites
* ~320 GB of data
* ~10,000 hours of recordings

Processing all of that data takes a lot of time. We could divide and conquer by giving
you all a subset of files to process, but it's really too big a task to coordinate. We
could also just leave it running on a single computer for ages, but the best answer here
is to use Imperial's [High Performance Computing (HPC)
services](https://www.imperial.ac.uk/computational-methods/hpc/).

This is an advanced topic, but the information below describes how we used the HPC to
generate the species identification files from the audio files for this year.

## Data collection and transfer

The recorders were retrieved and downloaded during November before they ran out of
storage and power and the files were all transferred into Box. In order to process the
files they then need to be transferred onto the file storage used for the HPC. The data
are arranged as site-by-site folders of WAV files.

## Computing setup

The HPC uses the [`conda`](https://docs.conda.io/en/latest/index.html) package
management tool, so first we need to use `conda` to define a virtual environment
containing all of the code needed. The file below shows the commands used to do this.

::::{admonition} Virtual environment setup
:class: dropdown

:::{literalinclude} HPC_setup.sh
:language: bash
:::

::::

## Running tasks on the HPC

We need to run three bulk processing tasks:

* download the acoustic files from Box onto the Research Data Store (RDS),
* calculating acoustic indices for all of the files, and
* identifying bird calls in all of the files using Birdnet.

Running each of these tasks on the HPC requires two files:

* A job submission script, written as a `bash` shell script, that tells the HPC what
  resources are needed to run the job and then sets the job running.
* The actual job script, which contains all of the code needed to complete the tasks.

Because there are a very large number of files and the processing is identical for each
site file, we can run these tasks as _array jobs_. By doing this, we can run the folders
in parallel: the HPC will submit the same task multiple times and we can use a subjob
index number to select a different site folders for each run. The scripts use the `-J`
argument to set which indices to pass to array jobs using the `PBS_ARRAY_INDEX`
environment variable.

### Downloading files from Box

This is a bit finicky. Using the script requires:

* A [Box developer
  token](https://developer.box.com/guides/authentication/tokens/developer-tokens) that
  is used to grant programmatic access to your files. These only last for an hour, so
  the job needs to be submitted quickly. There are more complex authentication options
  that auto refresh access tokens, but they need central approval. It is only
  short-lived but do not commit the file to GitHub once it has the token!
* The folder ID number for the root directory containing the site directories. This is
  fairly straightforward as it is in the URL when you look at the directory (e.g.
  `https://imperialcollegelondon.app.box.com/folder/437155837291` --> "437155837291").

You need to edit the `box_downloader_zipped.py` file to insert the token, folder ID and
the root download directory and then submit the script:

```bash
qsub -J 0-12 box_downloader_zipped.pbs.sh
```

::::{admonition} Box download submission script
:class: dropdown

:::{literalinclude} box_downloader_zipped.pbs.sh
:language: bash
:::

::::

::::{admonition} Box download script
:class: dropdown

:::{literalinclude} box_downloader_zipped.py
:language: python
:::

::::

After this download script has completed, you will need to unzip the directories so that
the WAV files can be processed by the next scripts.

```bash
# Unzipping large zip files on Linux systems can trip a built-in protection mechanism
# against zipbomb attacks. We need to turn this off to extract the acoustic files.
export UNZIP_DISABLE_ZIPBOMB_DETECTION=TRUE
for z in *.zip
do
  echo $z
  unzip -q $z
done
```

### Processing acoustic indices

The processing for the acoustic indices is basically identical to the example code used
in the practical with the Monkswood and Parsonage Down files. We use the
`soundecology::multiple_sounds` function and each subjob runs it on a single site
directory after submitting the script - because this is an R script and not Python, we
use 1-13 rather than 0-12 to index over the sites.

```bash
qsub -J 1-13 process_acoustic_indices.pbs.sh
```

::::{admonition} Acoustic index job submission script
:class: dropdown

:::{literalinclude} process_acoustic_indices.pbs.sh
:language: bash
:::

::::

::::{admonition} Acoustic index job script
:class: dropdown

:::{literalinclude} process_acoustic_indices.R
:language: R
:::

::::

Unfortunately, the `soundecology::multiple_sounds` function does not handle file errors
well. If a directory contains any corrupted WAV files or where the audio is unsuitable
for calculating indices then the subjob using the script above will fail. The output
files will be filled in to the point of failure, but the failing file itself is not
reported.

The alternative scripts below can be used to generate the same output files but using
individual calls to the different index functions and using the `try()` mechanism in R
to catch and handle errors without crashing. This does not use parallel processing so
runs much more slowly. The `-J` directive can be used to target particular subjob
numbers, but unfortunately only works with regular sequences and a given step size - the
code below targets 5 and 11.

```bash
qsub -J 5-12:6 process_acoustic_indices_no_parallel.pbs.sh
```

::::{admonition} Failure resistant acoustic index job submission script
:class: dropdown

:::{literalinclude} process_acoustic_indices_no_parallel.pbs.sh
:language: bash
:::

::::

::::{admonition} Acoustic index job script
:class: dropdown

:::{literalinclude} process_acoustic_indices_no_parallel.R
:language: R
:::

::::

### Running Birdnet identification

We swap tools for this task. The `birdnetR` package is very good, but it is mostly a
wrapper around the Python `birdnet` package and does not currently attempt to support
all of the Python analytical tools available. The job script here uses the
`model.predict_session` mechanism to speed up processing by sharing a single loaded
model across a set of worker processing multiple files.

:::{admonition} Hat tips 🎩🎓
:class: important

The Python code used here was reviewed and improved by Jared De Silva and Rhys
Preston-Allen. Many thanks to both of them for their support.

:::

The job script is set up to use the Birdnet 3.0 model by default but can be run with
different models (`3.0`, `2.4` and `perch` supported):

```bash
qsub -J 0-12 process_birdnet_session.pbs.sh
```

```bash
qsub -J 0-12 -v MODEL=perch process_birdnet_session.pbs.sh
```

::::{admonition} Birdnet job submission script
:class: dropdown

:::{literalinclude} process_birdnet_session.pbs.sh
:language: bash
:::

::::

::::{admonition} Birdnet job script
:class: dropdown

:::{literalinclude} process_birdnet_session.py
:language: python
:::

::::

## Compiling data

The data generated on the HPC is saved as a bunch of site specific files and output
directories and need compiling into single datasets.

### Compiling acoustic data

The acoustic index processing generates a CSV output for each site and acoustic index
(ACI, BI, NDSI). The `compile_acoustic_indices.R` is expecting to find a zip file
containing these outputs in `data/acoustics/acoustic_indices_from_hpc.zip` and extracts
a single CSV across sites with a column for each index. It also save a YAML file
containing values that are constant across all files for each index.

::::{admonition} Acoustic index compilation
:class: dropdown

:::{literalinclude} compile_acoustic_indices.R
:language: R
:::

::::

### Compiling Birdnet data

The Birdnet processing generates a directory with site-specific folders containing the
per-site predictions and a JSON file of processing details. The `compile_birdnet.R` file
is expecting to find zip files of these outputs for different models as
`data/acoustics/model_2.4.zip`, `data/acoustics/model_3.0.zip` and
`data/acoustics/model_perch.zip` and compiles a single results CSV across sites along
with a summary of processing details.

::::{admonition} Birdnet predictions compilation
:class: dropdown

:::{literalinclude} compile_birdnet.R
:language: R
:::

::::
