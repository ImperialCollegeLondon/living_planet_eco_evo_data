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

# Practical setup

Please go through these instructions carefully - setting up everything correctly at the
start of the module will help everything run smoothly and make it easier to help you if
you get stuck.

## Directory structure

These practicals use a strict directory structure to help ensure that scripts link to
data consistently and to keep everything organised. Please do stick with this structure
for this module, even if you have a different preferred R project structure!

You will need to create a new folder for the whole module (e.g. `eco_evo_data_science`).
At the end of the module, the full setup will look like this, although you can choose to
have more than one script file per practical.

```text
eco_evo_data_science
├── data
│   ├── acoustics
│   ├── bioinformatics
│   ├── camera_traps
│   ├── microclimate
│   └── spatial_methods
├── acoustics
│   ├── outputs
│   └── acoustics_script.R
├── bioinformatics
│   ├── outputs
│   └── bioinformatics_script.R
├── camera_traps
│   ├── outputs
│   └── camera_traps_script.R
├── microclimate
│   ├── outputs
│   └── microclimate_script.R
└── spatial_methods
    ├── outputs
    └── spatial_methods_script.R
```

## Practical data

The practical `data` directory contains subfolders with the data needed for each
practical and can be downloaded as a 1.7 GB zip file from Canvas:

<https://canvas.imperial.ac.uk/courses/10059/files?preview=2960672>

:::{admonition} Windows users and Zip files
The File Explorer in Windows can list the contents of zip archive files without actually
unpacking the archive. This can make it seem like a normal directory until you try and
load paths from R. You need to actively right click and *extract the files* from the
archive to use them.
:::

These practicals are designed to teach you how to use the data from the sensors and
recorders that you put out in the field in October. Some of the sensors will still need
to be collected and some of the data sets need you to do some processing, so some of the
practicals will use older example data but you will then be able to apply to the field
data.

<!-- panache does not understand definition lists -->
<!-- panache-ignore-start -->

Acoustics
: The Song Meters were collected from the field in November and the acoustics
  recordings have been downloaded for processing. This is a huge dataset and so the
  practical uses some smaller example datasets to teach the techniques and we provide
  processed outputs from your field data.

Bioinformatics
: We are using a dataset of eukaryotic 18S RNA sequences recovered from
  soil samples at the fractal network sites.

Camera Traps
: The camera traps were collected from the field in December and the
  imagery has been uploaded. In the practical, you will be creating a new camera trap
  dataset from these images and the practical uses an older dataset to demonstrate the
  modelling techniques.

Microclimate
: You will be collecting the microclimate recorders from the field at the
  start of the module and then converting and uploading the datasets. The practical uses
  similar data from last year to demonstrate the techniques.

Spatial Methods
: The spatial methods practical uses a large number of GIS datasets
  covering the field sites you have used at Silwood Park.

<!-- panache-ignore-end -->

## Required R packages

The sections below give the R packages and datasets required for the practicals. We are
using a wide range of packages:

* Most come from the standard [CRAN repository](https://cran.r-project.org/)
* Some are from the separate [Bioconductor project](https://bioconductor.org/)
* One is even installed from [GitHub](https://github.com/)

The `pak` package provides a single interface to handle all of those sources and can
also make use of some pre-built package libraries that speed up installation.

```r
# Install the pak package installer
install.packages('pak')
```

### Common packages

The following packages are used by several of the practicals:

```r
# General plotting, data manipulation tools and datetime handling
pak::pak(c(
  "ggplot2",
  "patchwork",
  "dplyr",
  "tidyr",
  "lubridate",
  "hms",
  "stringr"
))
# Community ecology functions
pak::pak("vegan")
```

### Acoustics methods practicals

The acoustic classifiers practical uses the `birdnetR` package, which requires that you
have installed Python on your computer. If you do not have Python installed then [follow
the installation instructions on the Python website](https://www.python.org/downloads/)
to install it before installing the required R packages. Note that you need to have
Python 3.11 or higher to run BirdNET.

Once you have Python installed, you will need to install the following R packages:

```r
# Core packages for handling WAV files in R, calculating acoustic indices
# and identifying bird calls
pak::pak(c('tuneR', 'seewave', 'soundecology'))
# Install development version of birdnetR that provides Birdnet 3.0 and new API
pak::pak(c('birdnet-team/birdnetR'))
# Used for plotting daily cycles
pak::pak(c('quantreg'))
```

### Bioinformatics practicals

```r
# Bioinformatics package to denoise amplicon sequencing data and infer ASVs
pak::pak("dada2")
# Bioinformatics package to import, store, analyse, and plot microbiome
# (and phylogenetic) sequencing data
pak::pak("phyloseq")
# Handles large biological sequences (e.g., DNA, RNA, proteins)
pak::pak("Biostrings")
# Sequence analysis tool
pak::pak("DECIPHER")
# Phylogeny building package
pak::pak("phangorn")
```

### Camera trap practical

This practical uses the `ctrest` package to model camera trap data. This uses
statistical models fitted using the [Stan program for Bayesian
analysis](https://mc-stan.org/). Unfortunately Stan requires code compilers for C++ to
define and run models, you will need to install compilers for your operating system:

::::{tab-set}

:::{tab-item} Mac OS

The easiest way to install compilers is using the [XCode Command Line
Tools](https://developer.apple.com/documentation/xcode/command-line-tools). You can do
this by opening the Terminal app, copy-pasting
`xcode-select --install`, and pressing enter. Follow the instruction to
install the software - it can take a while.

You can also use the [`brew` package manager](https://brew.sh/) to install Stan and
compilers, but XCode is easier.

:::

:::{tab-item} Windows

The CRAN repository provides a bundled set of developer tools for working with R on
Windows: [Rtools](https://cran.r-project.org/bin/windows/Rtools/). On that page, check
what appropriate version of `Rtools` for your R version and then download and install it.

:::

:::{tab-item} Linux

You may already have the required compilers on your machine but you can use the
following command to install the required tool chain: `sudo apt-get install build-essential`.
:::

::::

```r
# Reading data from XLSX files
pak::pak("readxl")
# Install the ctrest package for camera trap models directly from github
pak::pak("YoshihiroNakashima/ctrest@e199848d")
```

### Microclimate practical

You will need to install the following packages:

```r
pak::pak("janitor")
```

### Spatial methods practical

You will need to install the following packages:

```r
# GIS functionality for raster and vector data and a colour palette for maps
pak::pak(c("terra", "sf", "rcartocolor"))
# Regression tree models for classification
pak::pak("rpart")
```

## Linting and formatting R code

Making sure your code is well-written and readable is a really important part of any
data science workflow and it is really common for data scientists to use automatic tools
to help spot common problems and apply consistent formatting. All the code in the
practical notebooks has been checked using both linting and formatting.

### Linters

Linters spot problems in code including both outright errors - things that make the code
fail - and bad practice - using a pattern that makes the code harder to read or
maintain. There are several R linters:

* The [`lintr` package](https://lintr.r-lib.org/): this is an R package that runs
  linting on R code. It has been around for a very long time and pretty much defines the
  set of rules used to lint R code, but you don't have to use the R language to lint R
  code and it is rather slow.

* The [`jarl` R linter](https://jarl.etiennebacher.com/) is a linter for R code written
  using the Rust programming language. It basically does the same thing as `lintr` but
  does it much faster and is arguably easier to configure. The practical notebooks are
  linted using `jarl`.

### Formatters

Code formatters apply a common and consistent code format. This includes things like the
maximum line length, spacing of elements, quote styles and many other aspects of code
layout. Note that a formatter *does not change the code* just how it is laid out.

Formatters can feel very intrusive - they will change something to a pattern you do not
like as much. Modern formatters are often described as "opinionated" - meaning that they
have few configuration options and you just have to accept their format.

The `pre-commit` tool is configured to use the [`panache`](https://panache.bz/)
formatting and linting tool for Markdown notebooks. The main reason for using `panache`
is that it integrates linting and formatting of the contents of code cells using the
[`jarl` R linter](https://jarl.etiennebacher.com/) and the [`air` R
formatter](https://posit-dev.github.io/air/formatter.html). It also lints and formats
the surrounding Markdown - which is currently also linted and formatted by the `rumdl`
tool.

This is *really* important when collaborating on code, particularly when using GitHub.

## Managing R project libraries

One of the biggest problems with managing a large R project is keeping track of the
versions of R and packages used for the analysis. This is particularly true if you are
working in a big collaborative project - your code can fall apart *very* fast if people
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

If you want to try it out, then create a new project directory to try it in, just in
case it all goes wrong!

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
