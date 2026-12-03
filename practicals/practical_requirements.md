---
jupytext:
  formats: md:myst
  text_representation:
    extension: .md
    format_name: myst
    format_version: 0.13
    jupytext_version: 1.18.1
kernelspec:
  display_name: R
  language: R
  name: ir
---

# Required packages and data

If you are running these practicals on your own laptop then you will need to install
quite a few packages to get the code to run. The following sections give the core
packages required and then practical specific packages.

## Practical directory setup

Because these practicals link up and share data, you will need to create a `data`
directory within the practicals directory and then create folders for each practical:

* Create a directory for the practicals (e.g. `eco_evo_data_science`).
* Within this directory, create the `data`directory. This will contain subfolders with
  the data needed for each practical, which can be downloaded from:
  [https://imperialcollegelondon.app.box.com/v/eco-evo-data-science](https://imperialcollegelondon.app.box.com/v/eco-evo-data-science)
* For each practical, create a new directory to use for each practical:
  * `spatial_methods`: for the [Spatial Methods](./gis_practical/gis_practical.md)
    practical.
  * `microclimate`: for the
    [Microclimate](./microclimate/microclimate_sensor_analysis_EasyLog.md) practical.
  * `bioinformatics`: for the [Bioinformatics](./bioinformatics/bioinformatics_in_r.md)
    practicals.
  * `acoustics`: for the [Acoustics](./acoustics/introduction.md)
    practicals.
  * `camera_traps`: for the [Camera Traps](./camera_traps/ct_practical.md)
    practicals.

## Practical requirements

The sections below give the R packages and datasets required for each practical. If you
are familiar with using virtual environments, you may want to look at the [final
section](#managing-r-project-libraries) on managing the packages for the module using
the `uvr` package and project manager.

### Acoustics methods practicals

You will need to install the following packages:

```r
# Core acoustics packages
install.packages('tuneR')
install.packages('seewave')
install.packages('soundecology')
install.packages('dplyr')
install.packages('tidyr')
install.packages('ggplot2')
install.packages('lubridate')
install.packages('hms')
install.packages('vegan')
```

### Spatial methods practical

You will need to install the following packages:

```r
# Core GIS package
install.packages('terra')
install.packages('sf')
```

You will also need to download the practical data bundle:

* Download the SpatialMethods directory in the [Box site for the
  module](https://imperialcollegelondon.app.box.com/folder/353759097415) into the `data`
  directory.
* Download the SensorSites directory in the [Box site for the
  module](https://imperialcollegelondon.app.box.com/folder/353759097415) into the `data`
  directory.

### Microclimate practical

You will need to install the following packages:

```r
install.packages(janitor)     # for cleaning column names and general tidying
install.packages(patchwork)
```

You will also need to download the practical data bundle:

* Download the Microclimate directory in the [Box site for the
  module](https://imperialcollegelondon.app.box.com/folder/353759097415) into the `data`
  directory.
* Download the SensorSites directory in the [Box site for the
  module](https://imperialcollegelondon.app.box.com/folder/353759097415) into the `data`
  directory.

To retrieve the microclimate data from the EasyLog USB datalogger, you will need to download
the
[EasyLog USB Software](https://lascarelectronics.com/intl/software/easylog-software/easylog-usb/).
Note that the software is compatible with **Windows 10 and 11 only**.

### Camera trap practical

```r
# used to read the Excel datasheet
install.packages("readxl")
# used to wrangle data
install.packages("dplyr")
# used for plotting
install.packages("ggplot2")

# Install the ctrest packages directly from github
install.packages("pak")
pak::pak("YoshihiroNakashima/ctrest@e199848d")
```

### Bioinformatics practicals

```r
# Install libraries
if (!require("BiocManager", quietly = TRUE)) {
  install.packages("BiocManager")
}
# a bioinformatic package to denoise amplicon sequencing data and infer ASVs
BiocManager::install("dada2")
# a bioinformatic package to import, store, analyse, and plot microbiome
# (and phylogenetic) sequencing data
BiocManager::install("phyloseq")
# a package for handling large biological sequences (e.g., DNA, RNA, proteins)
BiocManager::install("Biostrings")
BiocManager::install("DECIPHER") # this can take a little while to install
# a package for plotting
install.packages("ggplot2")
 # a useful package for community ecology
install.packages("vegan")
install.packages("phangorn")
```

## Managing R project libraries

One of the biggest problems with managing a large R project is keeping track of the
versions of R and packages used for the analysis. This is particularly true if you are
working in a big collaborative project - your code can fall apart _very_ fast if people
are using different versions - but it is also vital for scientific reproduceability.
There are a number of tools for different aspects of managing R versions and packages,
but a recent one that covers basically all the ground with one tool is
[`uvr`](https://nbafrank.github.io/uvr/).

Before going any further:

* This is a more advanced code management topic. You do not need to do this and can run
  these practicals using your existing installation of R (either through R Studio or
  not) and your existing R library.
* The `uvr` package is new (first commit in March 2026) and is still in development
  (version 0.4.6) but it is used to develop and build these practicals. It is based on
  the similar and very popular `uv` package for managing Python projects.

If you want to try it out:

1. Install `uvr` following one of the [install
   methods](https://nbafrank.github.io/uvr/#install)
1. Download the [`uvr.toml` configuration
   file](https://raw.githubusercontent.com/ImperialCollegeLondon/living_planet_eco_evo_data/refs/heads/main/uvr.toml)
   for these practicals into your root practical directory.
1. From the command line in the root directory run: `uvr sync --no-dev` [^1]. This will
   create a new R library within the directory in a hidden `.uvr` folder. It also adds a
   `.Rprofile` file that points R to this library directory when it starts.

[^1]: The `--no-dev` flag is there because the `uvr.toml` includes a few packages that
    are used to build and develop this website but you do not need to run the
    practicals.
