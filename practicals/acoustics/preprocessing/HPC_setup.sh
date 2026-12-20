#! /bin/bash
# This script sets up a new R environment for processing the acoustics data on the HPC.

# We will use conda to create a new environment with the required packages. If a user
# has not installed conda, they can do so by running the following commands:
# module load miniforge/3
# miniforge-setup

# Once conda is installed, we can activate the conda commands and then create a new
# environment with the required R and python base packages:
# -  birdnet_analyzer requires python 3.11 - 3.13
eval "$(~/miniforge3/bin/conda shell.bash hook)"
conda create -n acoustics python=3.13 -c conda-forge

# Install python tools:
conda config --append channels conda-pypi
conda install -n acoustics birdnet-analyzer birdnet "boxsdk>=10" box_sdk_gen

# Can't install soundecology through conda, so use one of the provided module builds of
# R and add additional packages into a local library to make sure all the libraries link
# up as expected.

module load R/4.6.1-gfbf-2026.1
Rscript -e "install.packages(c('Matrix', 'soundecology', 'parallelly'), repos='https://cran.ma.imperial.ac.uk/', lib='/rds/general/user/dorme/home/R/x86_64-pc-linux-gnu-library/4.6')"
