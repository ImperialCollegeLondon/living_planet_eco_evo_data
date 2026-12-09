#!/bin/bash

# Calculate acoustic indices using an array job to run by site. The upper limit on the
# number of subjobs set in the -J directive needs to match the number of site
# directories in the root data directory used in the called R script. Because
# `soundecology::multiple_sounds` supports parallelisation, this requests the maximum 16
# CPUs for the small24 queue and explicitly sets that the job will require OMP threads
# for use in parallel processing.  Note that this uses R 1-based indexing to iterate
# over sites.

#PBS -lselect=1:ncpus=16:ompthreads=16:mem=128gb
#PBS -lwalltime=24:00:00
#PBS -J 1-13
#PBS -j oe
#PBS -o /rds/general/user/dorme/home/acoustics_2026/outputs/acoustic_indices_^array_index^.out

# Activate the R module
module load R/4.6.1-gfbf-2026.1

# Echo the R version and start time
R --version
echo -e "In PBS.SH and running"
date

# Run the acoustic indices R script
Rscript --vanilla /rds/general/user/dorme/home/acoustics_2026/process_acoustic_indices.R

# Echo the end time and unload the module
date
module unload R/4.6.1-gfbf-2026.1
