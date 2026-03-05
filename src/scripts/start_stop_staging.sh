#!/bin/bash
# ensure Piped commands fail when failure occurs, verses last command
set -o pipefail
# ---------------------------------------------------
#  Module: run_start_stop_staging.sh
# Purpose: Start or Stop Staging process if it cannot be done from Orchestration tool (Tidal)
#          Process will create an empty file in case of stop. Blocking the staging shell file from running
#          Process will delete the empty file in case of start. Blocking the staging shell file from running
# Arguments: _STAGING_BIT: start or stop. Start will delete an empty file. Stop will create an empty file
# ---------------------------------------------------
#  Change History
# Version      Date         Author          Comments
# V1.0         03/27/2023   Youssef T.      Initial Version
# V1.1         07/17/2023   Youssef T.      Fail the job if stop staging request sent while batch is running
# V1.2         04/24/2024   Youssef T.      Add check for rekey batch using BATCH_NAME and REKEY_STAGE_FILE variables.
# ---------------------------------------------------
# JOBNAME - is the name used by the message logging routine
# LOGDIR  - place to find logs
# PARMDIR - location of the file created
# ---------------------------------------------------
JOBNAME="run_start_stop_staging"
WORKDIR='/data/mkl/martech'
LOGDIR="$WORKDIR/logs"
PARMDIR="$WORKDIR/parms"


# ---------------------------------------------------
#  Log File Definitions
# ---------------------------------------------------
DATENOW=`date +%m%d%Y-%T`
LOGFILE=$LOGDIR/$JOBNAME$DATENOW"_$$.log"  # Log file
ERRFILE=$LOGDIR/$JOBNAME$DATENOW"_$$.err"  # Error file
echo "|| Logfile is :"$LOGFILE

#---------------------------------------------------------
# MAIN
#---------------------------------------------------------
echo "|| $DATENOW $JOBNAME $LINENO Job Started" | tee -a $LOGFILE

## Check the number of arguments is correct
if [ $# -lt 1 ]
then
  echo "|| [ERROR]: Not enough arguments provided. argument to start or stop staging." | tee -a $LOGFILE $ERRFILE
  exit 1
fi

STAGE_STATUS=$1
BATCH_NAME=${2-daily_update}
STAGE_FILE="$PARMDIR/BATCH_RUNNING"
REKEY_STAGE_FILE="$PARMDIR/REKEY_BATCH_RUNNING"

echo "|| ---------------------------------------------------"
echo "|| start_stop_staging process started"
echo "|| BATCH_NAME is : $BATCH_NAME"
echo "|| STAGE Request is : $STAGE_STATUS"
echo "|| ---------------------------------------------------"

#----------------------------------------------------------------
# If stop request for daily batch. Check if Rekey process running
#----------------------------------------------------------------
if [ $STAGE_STATUS == 'stop' ] && [ $BATCH_NAME == 'daily_update' ] && [ -f $REKEY_STAGE_FILE ];
then
while [ -f $REKEY_STAGE_FILE ]
do
  echo "|| Rekey Batch running! Waiting for 30 minutes!" | tee -a $LOGFILE
  sleep 1800 
done
fi

#----------------------------------------------------------------
# If stop request for rekey batch. Check if daily process running
#----------------------------------------------------------------
if [ $STAGE_STATUS == 'stop' ] && [ $BATCH_NAME == 'cr_rekey_batch' ] && [ -f $STAGE_FILE ];
then
while [ -f $STAGE_FILE ]
do
  echo "|| Daily Batch running! Waiting for 30 minutes!" | tee -a $LOGFILE
  sleep 1800 
done
fi

#----------------------------------------
# If stop request. Check if batch running
#----------------------------------------
if [ $STAGE_STATUS == 'stop' ] && [ $BATCH_NAME == 'daily_update' ] && [ -f $STAGE_FILE ]
then
	echo "|| A batch is already running. Staging ON HOLD For now" |  tee -a $LOGFILE
	echo "|| Exiting with error to avoid multi execution!" |  tee -a $LOGFILE
	echo "|| Check running batch!" |  tee -a $LOGFILE
	exit 99
fi

#-------------------------------------------
# If start request. Check if staging started
#-------------------------------------------
if [ $STAGE_STATUS == 'start' ] && [ $BATCH_NAME == 'daily_update' ] && [ ! -f $STAGE_FILE ]
then
	echo "|| STAGING running. No action needed!" |  tee -a $LOGFILE
  exit 0
fi

#------------------------------------------
# If stop request.
#------------------------------------------
if [ $STAGE_STATUS == 'stop' ] && [ $BATCH_NAME == 'cr_rekey_batch' ]
then
	echo "|| THIS IS A REKEY BATCH. STOPPING REGULAR BATCHES!" |  tee -a $LOGFILE
	touch $REKEY_STAGE_FILE
	echo "|| file $REKEY_STAGE_FILE created successfully!" |  tee -a $LOGFILE
fi
if [ $STAGE_STATUS == 'stop' ] && [ $BATCH_NAME == 'daily_update' ]
then
	echo "|| STOPPING STAGING!" |  tee -a $LOGFILE
	touch $STAGE_FILE
	echo "|| file $STAGE_FILE created successfully!" |  tee -a $LOGFILE
fi

#------------------------------------------
# If start request.
#------------------------------------------
if [ $STAGE_STATUS == 'start' ] && [ $BATCH_NAME == 'cr_rekey_batch' ]
then
	echo "|| THIS IS A REKEY BATCH. RESUMING REGULAR BATCHES!" |  tee -a $LOGFILE
	rm $REKEY_STAGE_FILE
	echo "|| file $REKEY_STAGE_FILE deleted successfully!" |  tee -a $LOGFILE
fi
if [ $STAGE_STATUS == 'start' ] && [ $BATCH_NAME == 'daily_update' ]
then
	echo "|| STARTING STAGING!" |  tee -a $LOGFILE
	rm $STAGE_FILE
	echo "|| file $STAGE_FILE deleted successfully!" |  tee -a $LOGFILE
fi
echo "|| ---------------------------------------------------"
echo "|| start_stop_staging process completed SUCCESSFULLY!!"
exit 0
