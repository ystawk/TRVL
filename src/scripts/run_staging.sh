#!/bin/bash
# ensure Piped commands fail when failure occurs, verses last command
set -o pipefail
# ---------------------------------------------------
#  Module:  run_staging.sh
#
#  Purpose:
#           file files basd on a file mask to stage to db 
#           NOTE:  this runs after run_registration.sh
#  
#
#  input(s) 
#           file_mask  - file mask for file(s) to process
#
#  output 
#           n/a
#
# ---------------------------------------------------
#  Change History
#
#  C. Palmer  2/17/2023  Creation
#  Y. Tawk    3/27/2023  Add condition to sleep if batch is running
#  Y. Tawk    8/1/2023   Switched the sleeping condition to registration
# ---------------------------------------------------
# JOBNAME  - is the name used by the message logging routine
# LOGDIR   - place to find logs
# REG_DIR - location of the data files to register
# STG_DIR - location of the data files to stage
# ---------------------------------------------------
JOBNAME="run_staging"
WORK_DIR="/data/mkl/martech"
LOGDIR="$WORK_DIR/logs"
REG_DIR="$WORK_DIR/trigger"
STG_DIR="$WORK_DIR/trigger/stg"


# ---------------------------------------------------
#  Log File Definitions
# ---------------------------------------------------
LOGFILE=$LOGDIR/$JOBNAME`date +%m%d%Y-%T`"_$$.log"  # Log file
ERRFILE=$LOGDIR/$JOBNAME`date +%m%d%Y-%T`"_$$.err"  # Error file
echo "Logfile is :"$LOGFILE


#--------------------------------------------------------
# function:  stage_file
# purpose:   stages file and removes trigger file
# input:     file_name
# author :   Chris Palmer
# date:      2/17/2023
#--------------------------------------------------------
stage_file()
{

   FILE_NAME=$1
   #------------------------------------------
   #  Message function start
   #------------------------------------------
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "stage_file()" $FILE_NAME | tee -a $LOGFILE
   echo "----------------------------------------------------" | tee -a $LOGFILE

   #------------------------------------------
   #  Run Staging
   #------------------------------------------
   python3 run_stage_load.py -filename $FILE_NAME | tee -a $LOGFILE 2>&1

   if [ $? -ne 0 ]
   then
      echo "ERROR:" "`date +%m%d%Y-%T`" $JOBNAME $LINENO "run_stage_load.py" | tee -a $LOGFILE
      return 1;
   fi
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "SUCCESS: run_stage_load.py" | tee -a $LOGFILE
   echo "----------------------------------------------------" | tee -a $LOGFILE

   #------------------------------------------
   #  remove trigger file
   #------------------------------------------
   rm $STG_DIR/$FILE_NAME | tee -a $LOGFILE 2>&1

   if [ $? -ne 0 ]
   then
      echo "ERROR:" "`date +%m%d%Y-%T`" $JOBNAME $LINENO "REMOVE $FILE_NAME" | tee -a $LOGFILE
      return 1;
   fi
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "REMOVED $FILE_NAME" | tee -a $LOGFILE
   echo "----------------------------------------------------" | tee -a $LOGFILE


   #------------------------------------------
   #  Message function completion
   #------------------------------------------
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "Completed stage_file()" | tee -a $LOGFILE
   echo "-----------------------------------------------------------------------" >> $LOGFILE

   return 0
}  # End of stage_file() function



#---------------------------------------------------------
# MAIN
#---------------------------------------------------------
echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "Job Started" | tee -a $LOGFILE


#---------------------------------
# check for input
#---------------------------------
if [ $# -lt 1 ];
then
   echo "ERROR: Required Arguments Not Provided - file_mask" | tee -a $LOGFILE $ERRFILE $2
   exit 1
fi

FILE_MASK=$1

echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "FILE_MASK:" $FILE_MASK | tee -a $LOGFILE

echo "====================================================" | tee -a $LOGFILE

#----------------------------------------------------------------
# check if files exist in the stg_dir based on the file mask provided
#----------------------------------------------------------------
ls $STG_DIR/$FILE_MASK 

if [ $? -ne 0 ]
then
   echo "INFO: No Files Found with the file_mask $FILE_MASK" | tee -a $LOGFILE $ERRFILE $2
   exit 0
fi

#----------------------------------------------------------------
# list files in the stg_dir based on the file mask provided
#   - keep count of the files
#   - get filename from the full qualified path
#   - run staging function
#----------------------------------------------------------------
FILE_CNT=0

ls $STG_DIR/$FILE_MASK | 
while
   read line
do
  FILE_CNT=`expr $FILE_CNT + 1`
  FILE=`basename $line`
  echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "File #$FILE_CNT : $FILE" | tee -a $LOGFILE
  echo "----------------------------------------------------" | tee -a $LOGFILE
  stage_file $FILE
  if [ $? -ne 0 ]
  then
     # Exit loop with Error
     exit 1;
  fi

done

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

