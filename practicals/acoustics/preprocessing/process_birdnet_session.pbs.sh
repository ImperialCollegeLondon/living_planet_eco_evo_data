#!/bin/bash

# Run birdnet identification by site, one site folder per subjob. The upper limit on the
# number of subjobs set in the -J directive needs to match the number of site
# directories in the root data directory used in the called python script. Note that
# this uses Pythonic 0-based indexing to iterate over sites.
#
# Before the first submission, load the models once on a login node so that they are in
# the model cache (the subjobs then run offline from the cache):
#
#   eval "$(~/miniforge3/bin/conda shell.bash hook)"
#   conda activate acoustics
#   echo "import birdnet
#   birdnet.load('acoustic', '3.0', 'tf')
#   birdnet.load('acoustic', '2.4', 'tf')
#   birdnet.load_perch_v2()" | python -

# The -v argument to qsub can be used to set:
#     MODEL: set to one of "3.0" (default), "2.4" or "perch"
#
# For example:
#     qsub -v MODEL=2.4 process_birdnet_session.pbs.sh
#
# Outputs will then be written to an output directory named using the model: "model_2.4"

#PBS -lselect=1:ncpus=8:mem=16gb
#PBS -lwalltime=08:00:00
#PBS -J 0-12
#PBS -j oe
#PBS -o /rds/general/user/dorme/home/acoustics_2026/outputs/birdnet_session_^array_index^.out

# Activate the conda environment
eval "$(~/miniforge3/bin/conda shell.bash hook)"
conda activate acoustics

# Echo the versions, cores and start time
python --version
echo "Node $(hostname), NCPUS=${NCPUS}"
date

# Run the birdnet python script
python /rds/general/user/dorme/home/acoustics_2026/process_birdnet_session.py

# Echo the end time and deactivate the conda acoustics environment
date
conda deactivate
