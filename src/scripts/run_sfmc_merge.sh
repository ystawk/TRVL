#!/bin/bash
# ensure Piped commands fail when failure occurs, verses last command
set -o pipefail
# ----------------------------------------------------
#  Module:  run_sfmc_merge.sh
#
#  Purpose:
#           Loop over SFMC directories located under/data/sfmc/
#           for every directory merge files using mergeFiles.sh
#           Upload merged files to S3 landing directory
#           Remove original files.
#  input(s) 
#           None
#
#  output 
#           n/a
#
# ----------------------------------------------------
#  Change History
#
#  Y. Tawk  5/2/2023  Creation
#
# ----------------------------------------------------
# JOBNAME  - is the name used by the message logging routine
# LOGDIR   - place to find logs
# PARMDIR - location of the control file 
# ----------------------------------------------------
## Source variable file
source ../parms/vars.in

WORK_DIR=$WORKING_DIR
S3_LANDING_DIR=$S3_LANDING_DIR
JOBNAME="run_sfmc_merge"
LOGDIR="$WORK_DIR/logs"
SFMC_DIR="$WORKING_DIR/data/sfmc"

# ---------------------------------------------------
#  Log File Definitions
# ---------------------------------------------------
LOGFILE=$LOGDIR/$JOBNAME`date +%m%d%Y-%T`"_$$.log"  # Log file
ERRFILE=$LOGDIR/$JOBNAME`date +%m%d%Y-%T`"_$$.err"  # Error file
echo "Logfile is :"$LOGFILE | tee -a $LOGFILE
echo "S3 landing directory is : $S3_LANDING_DIR" | tee -a $LOGFILE

#---------------------------------------------------------
# MAIN
#---------------------------------------------------------
echo "`date +%m%d%Y-%T`" $JOBNAME "Job Started" | tee -a $LOGFILE

#---------------------------------------------------------
# Loop over SFMC folder and merge files
#---------------------------------------------------------
for folder in $SFMC_DIR/* ; do
    if [ -d "$folder" ]; then
        # Set parameters needed for mergeFiles
        location="$folder/"
        merged_directory="$folder/merged/"
        filename=$(basename $folder)
        filepattern="*$filename*.csv"
        hasheader=y
        fileext=csv
        
        # ---------------------------------------------------
        #  STEP 1: Remove Space from SFMC Files
        # ---------------------------------------------------
        echo "Remove Space from SFMC Files for $filename" | tee -a $LOGFILE
        echo "==========================================" | tee -a $LOGFILE
        find $location/ -name "* *.csv" -type f -print0 | while read -d $'\0' f; do mv -v "$f" "${f// /}"; done | tee -a $LOGFILE

        #---------------------------------------------------------
        # STEP 2: Run merge files script
        #---------------------------------------------------------

        echo "Merging files in $location" | tee -a $LOGFILE
        echo "===============================" | tee -a $LOGFILE
        bash ./mergeFiles.sh $location $filename $filepattern $hasheader $fileext | tee -a $LOGFILE
        
        #---------------------------------------------------------
        # Check if subprocess finished successfully
        #---------------------------------------------------------
        if [ $? -ne 0 ]; then
            echo "Process Failed. Exiting!" | tee -a $LOGFILE
            exit 1;
        else
            echo "Process completed successfully for $location" | tee -a $LOGFILE
        fi

        #---------------------------------------------------------
        # STEP 3: Move merged files to S3
        #---------------------------------------------------------
        echo "Moving merged files to S3 directory" | tee -a $LOGFILE
        echo "===============================" | tee -a $LOGFILE
        aws s3 mv $merged_directory $S3_LANDING_DIR --recursive --exclude "*" --include "$filepattern" | tee -a $LOGFILE
        
        #---------------------------------------------------------
        # STEP 4: Remove original files 
        #---------------------------------------------------------
        echo "Removing original files from $location" | tee -a $LOGFILE
        echo "===============================" | tee -a $LOGFILE
        find $location -maxdepth 1 -type f -name "$filepattern" -exec rm -f {} \;  | tee -a $LOGFILE
        echo "Processing $filename Completed Successfully" | tee -a $LOGFILE
    fi
done

# Ensure Error code returned on failure
if [ $? -ne 0 ]; then
    return 1;
fi

echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "Job Completed" | tee -a $LOGFILE
exit 0