#!/bin/bash

# Downloads the site files from Box.

#PBS -lselect=1:ncpus=1:mem=128gb
#PBS -lwalltime=24:00:00
#PBS -J 0-12
#PBS -j oe
#PBS -o /rds/general/user/dorme/home/acoustics_2026/box_download_^array_index^.out

# Activate the conda environment containing the configured R environment
eval "$(~/miniforge3/bin/conda shell.bash hook)"
conda activate acoustics

# Echo the Python version and start time
python --version
echo -e "In PBS.SH and running"
date

# Run the birdnet R script
python /rds/general/user/dorme/home/acoustics_2026/box_downloader_zipped.py

# Echo the end time and deactivate the conda acoustics environment
date
conda deactivate
