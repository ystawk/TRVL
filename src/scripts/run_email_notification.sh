#!/bin/sh
################################################################################
# Purpose : Send Failure notification email for Staging process
# Arguments : N/A
################################################################################
# Version      Date         Author          Comments
# V1.0         07/13/2023   Youssef T.      Initial Version
# V1.1         07/18/2023   Youssef T.      Add variable to keep 1 script
################################################################################
SECTION=$1
DATE=`date +%Y-%m-%d`
FROM_EMAIL="noreply@travelers.com"
EMAIL_LIST="trvmeadevops@merkle.com"
EMAIL_SUBJECT="TRVL $SECTION Process Failed!"
EMAIL_BODY="$SECTION process failed on $DATE. Connect to TRVL VDI and check failed process"

echo "$EMAIL_BODY" | mailx -s "$EMAIL_SUBJECT" -r $FROM_EMAIL $EMAIL_LIST