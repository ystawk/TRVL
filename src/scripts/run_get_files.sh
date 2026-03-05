#!/bin/bash
# ensure Piped commands fail when failure occurs, verses last command
set -o pipefail
# ----------------------------------------------------
#  Module:  run_get_files.sh
#
#  Purpose:
#           CHRIS FIX THIS
#  
#
#  input(s) 
#           file_type  - file type to search the control file
#
#  control file
#  	    file_type
#  	    row_unique_id
#  	    file_location - s3 bucket name
#  	    file_location - s3 bucket path
#  	    file_mask 
#  	    last_timestamp_retrieved
#  	    target_location
#  output 
#           n/a
#
# ----------------------------------------------------
#  Change History
#
#  C. Palmer  V1   3/12/2023  Creation
#  Y. Tawk    V2   5/4/2023   Update logic to spool file list to a temp file only at the first loop
#  Y. Tawk    V3   6/15/2023  Update process to call Python pull instead of Unix
#  A. White   V3   11/14/2023 Add file pull interval logic to overwrite $PROCDATE - workaround to allow catchup of feeds with high file qty
# ----------------------------------------------------
# JOBNAME  - is the name used by the message logging routine
# LOGDIR   - place to find logs
# PARMDIR - location of the control file 
# ----------------------------------------------------
JOBNAME="run_get_files"
WORKDIR="/data/mkl/martech"
LOGDIR="$WORKDIR/logs"
PARMDIR="$WORKDIR/parms"
TEMPDIR="$WORKDIR/temp"
# ---------------------------------------------------
#  Log File Definitions
# ---------------------------------------------------
LOGFILE=$LOGDIR/$JOBNAME`date +%m%d%Y-%T`"_$$.log"  # Log file
ERRFILE=$LOGDIR/$JOBNAME`date +%m%d%Y-%T`"_$$.err"  # Error file
echo "Logfile is :"$LOGFILE

# ---------------------------------------------------
#  Control File Definitions
# ---------------------------------------------------
DATAFILE_CNTL="$PARMDIR/TRVL_DATA_FILE.cntl"
DATAFILE_LOCK="$PARMDIR/TRVL_DATA_FILE.lock"
TEMPFILE="$PARMDIR/TRVL_DATA_FILE.$$.tmp"

#  NUMBER OF MINUTES TO OFFSET PROCESS DATE
MIN_OFFSET="10"

#--------------------------------------------------------
# function:  process_cntl
# purpose:   processes control file entry
# input:     control file line
# author :   Chris Palmer
# date:      3/12/2023
#--------------------------------------------------------
process_cntl()
{

   CNTL_LINE=$1
   #------------------------------------------
   #  Message function start
   #------------------------------------------
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "process_cntl()" $CNTL_LINE | tee -a $LOGFILE
   echo "----------------------------------------------------" | tee -a $LOGFILE
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "PROCDATE" $PROCDATE | tee -a $LOGFILE


   #------------------------------------------
   #  PARSE CONTROL LINE and PRINT
   #------------------------------------------
   CNTL_LINENUM=`echo $CNTL_LINE |cut -f2 -d" "`
   CNTL_BUCKET=`echo $CNTL_LINE |cut -f3 -d" "`
   CNTL_LOCATION=`echo $CNTL_LINE |cut -f4 -d" "`
   CNTL_MASK=`echo $CNTL_LINE |cut -f5 -d" "`
   CNTL_DATE=`echo $CNTL_LINE |cut -f6 -d" "`
   CNTL_TARGET=`echo $CNTL_LINE |cut -f7 -d" "`
   CNTL_INTERVAL=`echo $CNTL_LINE |cut -f8 -d" "`
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "CNTL LINENUM:" $CNTL_LINENUM | tee -a $LOGFILE
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "CNTL LOCATION:" $CNTL_LOCATION | tee -a $LOGFILE
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "CNTL MASK:" $CNTL_MASK | tee -a $LOGFILE
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "CNTL DATE:" $CNTL_DATE | tee -a $LOGFILE
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "CNTL TARGET:" $CNTL_TARGET | tee -a $LOGFILE
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "CNTL INTERVAL:" $CNTL_INTERVAL | tee -a $LOGFILE

   #------------------------------------------
   #  Check file pull interval and overwrite $PROCDATE if requested
   #------------------------------------------
   # AWHITE 20231114
   if [ "$CNTL_INTERVAL" != "" ]
   then 
      echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "File pull interval requested. Checking if current proc time is less than" $CNTL_INTERVAL "hours from previous proc time." | tee -a $LOGFILE
      REFORMAT_CTLDATE="${CNTL_DATE:0:4}-${CNTL_DATE:4:2}-${CNTL_DATE:6:2} ${CNTL_DATE:8:2}:${CNTL_DATE:10:2}:${CNTL_DATE:12:2}"
      INTERVALDATE=`date -d "$REFORMAT_CTLDATE $CNTL_INTERVAL hours hence" '+%Y%m%d%H%M%S'`

      echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "PROCDATE (current proc time) is" $PROCDATE | tee -a $LOGFILE
      echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "CNTL DATE (previous proc time) is" $CNTL_DATE | tee -a $LOGFILE
      echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "File pull interval time" $INTERVALDATE "is" $CNTL_INTERVAL " hours from previous proc time" | tee -a $LOGFILE

      if [ $INTERVALDATE -lt $PROCDATE ]
      then
         PROCDATE=$INTERVALDATE
         echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "PROCDATE overwritten. New value is "$PROCDATE | tee -a $LOGFILE
      fi
   else
      echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "File pull interval not requested. Pulling files til current time." | tee -a $LOGFILE

   fi
   # End AWHITE 20231114

   #------------------------------------------
   #  Process ENTRY
   #------------------------------------------
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "FILE RETRIEVAL STARTED!" | tee -a $LOGFILE
   python3 run_get_files.py -bucket_name $CNTL_BUCKET -prefix_path $CNTL_LOCATION -file_pattern $CNTL_MASK -process_date $CNTL_DATE -current_date $PROCDATE -destination_path $CNTL_TARGET
   
   #Ensure Error code returned on failure
   PY_OUT=${PIPESTATUS[0]}
   if [ $PY_OUT -ne 0 ]
   then
      echo 'ERROR ($PY_OUT): While running python script' | tee -a $LOGFILE
      return $PY_OUT;
   fi

   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO " FILE RETRIEVAL COMPLETED SUCCESSFULLY!"
   
   #-------------------------------------------
   #  Update CNTL RECORD
   #-------------------------------------------
   (
      flock -e -w 5 200
      sed  '/'"$FILE_TYPE $CNTL_LINENUM "'/ s/'"$CNTL_DATE"'/'"$PROCDATE"'/g' $DATAFILE_CNTL > $TEMPFILE
      mv $TEMPFILE $DATAFILE_CNTL >> $LOGFILE 2>&1
      if [ $? -ne 0 ]
      then
         echo "ERROR:" "`date +%m%d%Y-%T`" $JOBNAME $LINENO "FILE MOVE" | tee -a $LOGFILE  >> $ERRFILE
         return 1;
      fi
   ) 200>$DATAFILE_LOCK

   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "UPDATED CONTROL FILE" | tee -a $LOGFILE

   #------------------------------------------
   #  Message function completion
   #------------------------------------------
   echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "Completed process_cntl()" | tee -a $LOGFILE
   echo "-----------------------------------------------------------------------" >> $LOGFILE

   return 0
}  # End of process_cntl() function



#---------------------------------------------------------
# MAIN
#---------------------------------------------------------
echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "Job Started" | tee -a $LOGFILE

#---------------------------------
# check for input
#---------------------------------
if [ $# -lt 1 ];
then
   echo "ERROR: Required Argument Not Provided - file_type" | tee -a $LOGFILE $ERRFILE $2
   exit 1
fi

FILE_TYPE=$1

echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "FILE_TYPE:" $FILE_TYPE | tee -a $LOGFILE

#-----------------------------------
# make sure control file is readable
#   DATAFILE
#-----------------------------------
if [ ! -r $DATAFILE_CNTL ];
then
   echo "ERROR: Data File Control File can't be read:" $DATAFILE_CNTL \
               | tee -a $LOGFILE $ERRFILE $2
   exit
fi

echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "DATA FILE CNTL FILE:" $DATAFILE_CNTL | tee -a $LOGFILE

#-----------------------------------
# Get the Processing Date
#   Process Date
#-----------------------------------
CURDATE=`date '+%Y-%m-%d %T'`
echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "CURRENT DATE:" $CURDATE | tee -a $LOGFILE
echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "MIN_OFFSET:" $MIN_OFFSET | tee -a $LOGFILE

PROCDATE=`date -d "$CURDATE $MIN_OFFSET minutes ago" '+%Y%m%d%H%M%S'`
echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "PROCESSING DATE:" $PROCDATE | tee -a $LOGFILE

echo "====================================================" | tee -a $LOGFILE
#----------------------------------------------------------------
# Find Data in Control File for FILE_TYPE
#----------------------------------------------------------------
cat $DATAFILE_CNTL | grep "^$FILE_TYPE" |
while
  read line
do
  CNTL_ENTRY=$line

  echo "====================================================" | tee -a $LOGFILE
  echo "`date +%m%d%Y-%T`" $JOBNAME $LINENO "CONTROL ENTRY#$CNTL_CNT : $CNTL_ENTRY" | tee -a $LOGFILE
  echo "====================================================" | tee -a $LOGFILE
  process_cntl "$CNTL_ENTRY"
  if [ $? -ne 0 ]
  then
     # Exit loop with Error
     exit 1;
  fi

  echo "====================================================" | tee -a $LOGFILE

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
