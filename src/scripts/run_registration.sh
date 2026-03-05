#!/bin/bash
# ensure Piped commands fail when failure occurs, verses last command
set -o pipefail
# ---------------------------------------------------
#  Module:  run_registration.sh
#
#  Purpose:
#           find files based on the file mask to be registered 
#  
#
#  input(s) 
#           file_mask  - file mask for file(s) to process
#           batch_name - batch to register file
#           skip_row_count - optional - skips row count in registration job
#
#
#  output 
#           n/a
#
# ---------------------------------------------------
#  Change History
#
#  C. Palmer  2/17/2023  Creation
#  Y. Tawk    8/01/2023   Added condition for the batch status
#  Y. Tawk    8/14/2023   Move check for batch status after file validation

# ---------------------------------------------------
# JOBNAME  - is the name used by the message logging routine
# LOGDIR   - place to find logs
# REG_DIR - location of the data files to register
# STG_DIR - location of the data files to stage
# ---------------------------------------------------
JOBNAME="run_registration"
WORK_DIR="/data/mkl/martech"
LOGDIR="$WORK_DIR/logs"
REG_DIR="$WORK_DIR/trigger"
STG_DIR="$REG_DIR/stg"
STG_FILE="$WORK_DIR/parms/BATCH_RUNNING"
# ---------------------------------------------------
#  Log File Definitions
# ---------------------------------------------------
LOGFILE=$LOGDIR/$JOBNAME`date +%m%d%Y-%T`"_$$.log"  # Log file
ERRFILE=$LOGDIR/$JOBNAME`date +%m%d%Y-%T`"_$$.err"  # Error file
echo "Logfile is :"$LOGFILE


#--------------------------------------------------------
# function:  register_file
# purpose:   registers file and moves trigger file
# input:     file_name
# author :   Chris Palmer
# date:      2/17/2023
#--------------------------------------------------------
register_file()
{

   FILE_NAME=$1
   #------------------------------------------
   #  Message function start
   #------------------------------------------
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "register_file()" $FILE_NAME | tee -a $LOGFILE
   echo "----------------------------------------------------" | tee -a $LOGFILE

   #------------------------------------------
   #  Run Registration
   #------------------------------------------
   python3 clnt_receive_data_file.py -filename $FILE_NAME -batch_name $BATCH_NAME $SKIP_COUNT | tee -a $LOGFILE 2>&1

   if [ $? -ne 0 ]
   then
      echo "ERROR:" "`date +%m%d%Y-%T`" $JOBNAME $LINENO "clnt_receive_data_file.py" | tee -a $LOGFILE
      return 1;
   fi
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "SUCCESS: clnt_receive_data_file.py" | tee -a $LOGFILE
   echo "----------------------------------------------------" | tee -a $LOGFILE

   #------------------------------------------
   #  Move trigger file
   #------------------------------------------
   mv $REG_DIR/$FILE_NAME $STG_DIR/. | tee -a $LOGFILE 2>&1

   if [ $? -ne 0 ]
   then
      echo "ERROR:" "`date +%m%d%Y-%T`" $JOBNAME $LINENO "FILE MOVE $FILE_NAME" | tee -a $LOGFILE
      return 1;
   fi
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "MOVED $FILE_NAME TO $STG_DIR" | tee -a $LOGFILE
   echo "----------------------------------------------------" | tee -a $LOGFILE


   #------------------------------------------
   #  Message function completion
   #------------------------------------------
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "Completed register_file()" | tee -a $LOGFILE
   echo "-----------------------------------------------------------------------" >> $LOGFILE

   return 0
}  # End of register_file() function



#---------------------------------------------------------
# MAIN
#---------------------------------------------------------
echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "Job Started" | tee -a $LOGFILE


#---------------------------------
# check for input
#---------------------------------
if [ $# -lt 2 ];
then
   echo "ERROR: Required Argments Not Provided - file_mask, batch_name" | tee -a $LOGFILE $ERRFILE $2
   exit 1
fi

FILE_MASK=$1
BATCH_NAME=$2

echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "FILE_MASK:" $FILE_MASK | tee -a $LOGFILE
echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "BATCH_NAME:" $BATCH_NAME | tee -a $LOGFILE

# check for optional input
if [ $# -eq 3 ];
then
   SKIP_COUNT="-record_count 0"
else
   SKIP_COUNT=""
fi

echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "SKIP_COUNT:" $SKIP_COUNT | tee -a $LOGFILE
echo "====================================================" | tee -a $LOGFILE

#----------------------------------------------------------------
# check if files exist in the reg_dir based on the file mask provided
#----------------------------------------------------------------
ls $REG_DIR/$FILE_MASK 

if [ $? -ne 0 ]
then
   echo "INFO: No Files Found with the file_mask $FILE_MASK" | tee -a $LOGFILE $ERRFILE $2
   exit 0
fi

#----------------------------------------------------------------
# check if batch is running. Sleep until completed.
#----------------------------------------------------------------

while [ -f $STG_FILE ]
do
  echo "Batch running! Waiting for 10 minutes!" | tee -a $LOGFILE
  sleep 600 
done

#----------------------------------------------------------------
# list files in the reg_dir based on the file mask provided
#   - keep count of the files
#   - get filename from the full qualified path
#   - run registration function
#----------------------------------------------------------------
FILE_CNT=0

ls $REG_DIR/$FILE_MASK | 
while
   read line
do
  FILE_CNT=`expr $FILE_CNT + 1`
  FILE=`basename $line`
  echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "File #$FILE_CNT : $FILE" | tee -a $LOGFILE
  echo "----------------------------------------------------" | tee -a $LOGFILE
  register_file $FILE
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

