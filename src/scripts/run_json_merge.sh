#!/bin/bash
# ensure Piped commands fail when failure occurs, verses last command
set -o pipefail

# ----------------------------------------------------
#  Module:  run_json_merge.sh
#
#  Purpose:
#           Loop over TEALIUM directories located under/data/tealium/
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
#  C. Palmer  3/12/2023  Creation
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
JOBNAME="run_json_merge"
LOGDIR="$WORK_DIR/logs"
TEAILUM_DIR="$WORKING_DIR/data/tealium"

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
# Loop over TEALIUM folder and merge files
#---------------------------------------------------------
for folder in $TEAILUM_DIR/* ; do
    if [ -d "$folder" ]; then

        # Set parameters needed for mergeFiles
        location="$folder/"
        merged_directory="$folder/merged/"
        filename=$(basename $folder)
        filepattern="*$filename*"
        hasheader=n
        fileext=txt
        
        echo "Processing $folder data!" | tee -a $LOGFILE
        echo "location is : $folder" | tee -a $LOGFILE
        echo "filepattern is : $filepattern" | tee -a $LOGFILE
        echo "hasheader is : $hasheader" | tee -a $LOGFILE
        echo "fileext is : $fileext" | tee -a $LOGFILE

        #---------------------------------------------------------
        # STEP 1: # add EOF character if not found
        #---------------------------------------------------------
        echo "Adding EOL for $folder Files" | tee -a $LOGFILE
        echo "===============================" | tee -a $LOGFILE
        find $location/ -name "*$filepattern*" -type f -print0 | while read -d $'\0' f; do sed -i -e '$a\' "$f"; done | tee -a $LOGFILE
  
        #---------------------------------------------------------
        # STEP 2: Run merge files script
        #---------------------------------------------------------
        echo "===============================" | tee -a $LOGFILE
        echo "Merging files in $location" | tee -a $LOGFILE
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

        #-------------------------------------------------------------------------
        # STEP 3: Adjust merged files to have the json records on different lines. 
        #-------------------------------------------------------------------------
        echo "===============================" | tee -a $LOGFILE
        echo "Aligning merged files" | tee -a $LOGFILE
        find $merged_directory -name "$filename*merged*" -type f -print0 | while read -d $'\0' f; do sed -i 's/}{\"Records\"/}\n{\"Records\"/g' "$f"; done | tee -a $LOGFILE

        #---------------------------------------------------------
        # STEP 4: Move merged files to S3
        #---------------------------------------------------------
        echo "===============================" | tee -a $LOGFILE
        echo "Moving merged files to S3 directory" | tee -a $LOGFILE
        aws s3 mv $merged_directory $S3_LANDING_DIR --recursive --exclude "*" --include "$filepattern" | tee -a $LOGFILE

        #---------------------------------------------------------
        # STEP 5: Remove original files 
        #---------------------------------------------------------
        echo "===============================" | tee -a $LOGFILE
        echo "Removing original files" | tee -a $LOGFILE
        find $location -maxdepth 1 -type f -name "$filepattern" -exec rm -f {} \; | tee -a $LOGFILE
        echo "Processing $filename Completed Successfully" | tee -a $LOGFILE        
    fi
done

# Ensure Error code returned on failure
if [ $? -ne 0 ]; then
    return 1;
fi

echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "Job Completed" | tee -a $LOGFILE
exit 0