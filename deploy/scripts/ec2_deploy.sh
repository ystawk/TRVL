#!/bin/bash
####################################################
# Script to generate the needed directories for TRVL
####################################################
echo "==============================="
echo "Building the structure needed for Merkle Martech Solution"
mkdir data
mkdir data/excel_to_csv
mkdir data/sfmc
mkdir data/tealium
mkdir data/sfmc/email_bounce
mkdir data/sfmc/email_bounce/merged
mkdir data/sfmc/email_click
mkdir data/sfmc/email_click/merged
mkdir data/sfmc/email_notsent
mkdir data/sfmc/email_notsent/merged
mkdir data/sfmc/email_open
mkdir data/sfmc/email_open/merged
mkdir data/sfmc/email_sent
mkdir data/sfmc/email_sent/merged
mkdir data/sfmc/email_unsubscribe
mkdir data/sfmc/email_unsubscribe/merged
mkdir data/sfmc/sms_bounce
mkdir data/sfmc/sms_bounce/merged
mkdir data/sfmc/sms_mobileoptin
mkdir data/sfmc/sms_mobileoptin/merged
mkdir data/sfmc/sms_mobileoptout
mkdir data/sfmc/sms_mobileoptout/merged
mkdir data/sfmc/sms_sent
mkdir data/sfmc/sms_sent/merged
mkdir data/tealium/evt
mkdir data/tealium/evt/merged
mkdir data/tealium/aud
mkdir data/tealium/aud/merged
mkdir logs
mkdir logs/Archive
mkdir parms
mkdir scripts
mkdir temp
mkdir trigger
mkdir trigger/stg

chmod 775 -R data
chmod 775 -R logs
chmod 775 -R parms
chmod 775 -R scripts
chmod 775 -R temp
chmod 775 -R trigger

echo "Completed building the structure needed for Merkle Martech Solution!"
echo "Good Coding!!"