#!/bin/bash
# ensure Piped commands fail when failure occurs, verses last command
set -o pipefail
# ----------------------------------------------------
#  Module:  run_staging_from_view.sh
#
#  Purpose:
#           stage data sourced from database views
#  
#
#  input(s) 
#           view_database - sourced from vars.in file
#           view_schema   - parameter for view schema
#           view_name     - parameter for view name
#           source_code   - parameter for source code
#
#  output 
#           n/a
#
# ----------------------------------------------------
#  Change History
#
#  Y. Tawk    3/27/2023  Initial version
#  Y. Tawk    7/07/2023  Update logic to bypass BATCH_RUNNING check for KB load
# ----------------------------------------------------
# JOBNAME - is the name used by the message logging routine
# LOGDIR  - place to find logs
# REG_DIR - location of the data files to register
# STG_DIR - location of the data files to stage
# ----------------------------------------------------
## Source variable file
source ../parms/vars.in

JOBNAME="run_staging_from_view"
WORK_DIR=$WORKING_DIR
LOGDIR="$WORK_DIR/logs"
REG_DIR="$WORK_DIR/trigger"
STG_DIR="$WORK_DIR/trigger/stg"
STG_FILE="$WORK_DIR/parms/BATCH_RUNNING"

# ---------------------------------------------------
#  Log File Definitions
# ---------------------------------------------------
LOGFILE=$LOGDIR/$JOBNAME`date +%m%d%Y-%T`"_$$.log"  # Log file
ERRFILE=$LOGDIR/$JOBNAME`date +%m%d%Y-%T`"_$$.err"  # Error file
echo "Logfile is :"$LOGFILE

#---------------------------------------------------------
# MAIN
#---------------------------------------------------------
echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "Job Started" | tee -a $LOGFILE

#---------------------------------
# check for input
#---------------------------------
if [ $# -lt 2 ];
then
   echo "ERROR: Required Arguments Not Provided : view_name and source_code are required " | tee -a $LOGFILE $ERRFILE $2
   exit 1
fi

VIEW_DATABASE=$SF_DB_NAME
VIEW_SCHEMA=$SF_INPUT_DB_SCHEMA_NAME
VEW_NAME=$1
## source coude variable. ^^ will set the variable to uppercase
SOURCE_CODE=${2^^}
BATCH_NAME=${3-daily_update}
OVERWRITE=${4-no}
echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "VIEW_DATABASE:" $VIEW_DATABASE | tee -a $LOGFILE
echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "VIEW_SCHEMA:" $VIEW_SCHEMA | tee -a $LOGFILE
echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "VEW_NAME:" $VEW_NAME | tee -a $LOGFILE
echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "SOURCE_CODE:" $SOURCE_CODE | tee -a $LOGFILE

echo "====================================================" | tee -a $LOGFILE

#----------------------------------------------------------------
# check if batch is running. Sleep until completed.
#----------------------------------------------------------------

if [ "$SOURCE_CODE" != "KB_HYGIENE_OUTPUT" ]  && [ "$SOURCE_CODE" != "KB_MATCH_OUTPUT" ];
then
while [ -f $STG_FILE ]
do
  echo "Batch running! Waiting for 5 minutes!" | tee -a $LOGFILE
  sleep 300 
done
fi

echo "KB staging or no batch running! Proceeding to stage the view!" | tee -a $LOGFILE
echo "====================================================" | tee -a $LOGFILE
#------------------------------------------
#  Run Staging
#------------------------------------------
python3 run_stage_from_view.py -view_database $VIEW_DATABASE -view_schema $VIEW_SCHEMA -view_name $VEW_NAME -source_code $SOURCE_CODE -overwrite $OVERWRITE | tee -a $LOGFILE 2>&1

# Ensure Error code returned on failure
if [ $? -ne 0 ]
then
   exit 1;
fi


# -----------------------------------
# Clean up old log files
#   move +7 days to Archive
#   remove +14 days from Archive
# -----------------------------------
find $LOGDIR -maxdepth 1 -name "*.*" -mtime +7 -type f -exec mv "{}" $LOGDIR/Archive/. \;
find $LOGDIR/Archive -name "*.*" -mtime +14 -type f -exec rm -f "{}" \;


echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "Job Completed" | tee -a $LOGFILE
exit 0