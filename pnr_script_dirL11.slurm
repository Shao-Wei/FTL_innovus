#!/bin/bash
#SBATCH --export=NONE        #Do not propagate environment
#SBATCH --get-user-env=L     #Replicate login environment

##NECESSARY JOB SPECIFICATIONS
#SBATCH --job-name=job_ftl_pnr_dirL11
#SBATCH --mail-type=END,FAIL   #Send email on job end or failure
#SBATCH --mail-user=shaowei22@tamu.edu
#SBATCH --time=120:00:00       
#SBATCH --ntasks=1                 #Request 1 task
#SBATCH --ntasks-per-node=1        #Request 1 task/core per node
#SBATCH --mem=20G                  #Request 2560MB (2.5GB) per node
#SBATCH --output=results/dirL11/job_ftl_pnr_dirL11.%j    #Send stdout/err to "Example1Out.[jobID]"
#SBATCH --partition=cpu-research
#SBATCH --qos=olympus-cpu-research

load-ecen-449
source /opt/coe/cadence/DDI231/setup.DDI231.linux.bash
python3 pnr_script.py dirL11

