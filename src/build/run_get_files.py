##################
#------------------------------------------------------------------------------
# Purpose: Script to parse the files to pull from S3 repo. subprocess of run_get_files.sh
# Arguments: bucket_name : file containing a list of  the files to process and determine the ones to pull
#            prefix_path : Date of last processing 
#            file_pattern : REGEXP to use for the search criteria
#            process_date : Date of last execution
#            current_date : Date of current execution
#            destination_path: Path for local repo to download files from S3 bucket(s)
# Assumption: S3 bucket time is in UTC. Time passed should also be in UTC or more files will be pulled down.
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  Y. Tawk   2023-06-14    Initial Version
#------------------------------------------------------------------------------
###########################################  START HEADER
#Import needed Utilities
import argparse
from sys import exit
from datetime import datetime, timedelta
import boto3
import re
import os
#import time

#import pandas as pd
#from sqlalchemy import text

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-bucket_name','--bucket_name', help='Description', required=True)
parser.add_argument('-prefix_path','--prefix_path', help='Description', required=True)
parser.add_argument('-file_pattern','--file_pattern', help='Description', required=True)
parser.add_argument('-process_date','--process_date', help='Description', required=True)
parser.add_argument('-current_date','--current_date', help='Description', required=True)
parser.add_argument('-destination_path','--destination_path', help='Description', required=True)
args = parser.parse_args()

bucket_name = args.bucket_name
prefix_path = args.prefix_path
file_pattern = args.file_pattern
process_date = datetime.strptime(args.process_date,'%Y%m%d%H%M%S')
current_date = datetime.strptime(args.current_date,'%Y%m%d%H%M%S')
destination_path = args.destination_path

#Validate Required Fields
if bucket_name is None:
    print('bucket_name argument is required')
    exit(InvalidArgsCode)

if prefix_path is None:
    print('prefix_path argument is required')
    exit(InvalidArgsCode)

if file_pattern is None:
    print('file_pattern argument is required')
    exit(InvalidArgsCode)

if process_date is None:
    print('process_date argument is required')
    exit(InvalidArgsCode)

if current_date is None:
    print('current_date argument is required')
    exit(InvalidArgsCode)

if destination_path is None:
    print('process_date argument is required')
    exit(destination_path)

starttime = datetime.now().replace(microsecond=0)
print ('-----------------------------------------------')
print ('|| Starting File Search!')
print ('|| Process Started at : ' + str(starttime))
print ('-----------------------------------------------')
print ('|| List of variables passed to the process: ')
print ('|| bucket_name is      : ' + bucket_name)
print ('|| prefix_path is      : ' + prefix_path)
print ('|| file_pattern is     : ' + file_pattern)
print ('|| process_date is     : ' + str(process_date))
print ('|| current_date is     : ' + str(current_date))
print ('|| destination_path is : ' + destination_path)
print ('-----------------------------------------------')
## Function for AWS pagination
def list_s3_objects (bucket, prefix, pattern, pdate, currDate):
    try:
        s3 = boto3.client('s3')
        paginator = s3.get_paginator('list_objects_v2')
        page_iterator = paginator.paginate (Bucket=bucket, Prefix=prefix)
        pattern = r''+ pattern +''
        commandList = []
        #Loop over pages
        for page in page_iterator:
            if 'Contents' in page:
                objects = page['Contents']
                for obj in objects:
                    key = obj['Key']
                    insert_time = obj ['LastModified'].replace(tzinfo=None)
                    #check pattern and time
                    if re.match (pattern, key) and insert_time > pdate and insert_time <= currDate:
                        commandLine = bucket + '/' + key
                        commandList.append (commandLine)
        return commandList
    except Exception as e:
        errorStr = 'ERROR (execSubProcess)' + str(e)
        print(errorStr)
        raise
# Function to download the files
def pull_s3_objects (commandList, destination):
    try:
        commandPrefix = 'aws s3 cp "s3://'
        for i in commandList:
            cmd =commandPrefix + i + '" ' + destination
            cmd_result = os.system(cmd)
            if cmd_result != 0:
                print ('|| Failed to download file from S3. Exit Program')
                print ('|| Failed command is : ' + cmd)
                exit (errorCode)
        return 1
    except Exception as e:
        errorStr = 'ERROR (execSubProcess)' + str(e)
        print(errorStr)
        raise
## Main
print ('|| Retrieve the list of files added since last execution')
commandList = list_s3_objects (bucket_name, prefix_path, file_pattern, process_date, current_date)

listLen = len(commandList)
if listLen == 0:
    print ('|| No files added since last run. Time to exit !')
    exit (successCode)

print ('|| File Search completed successfully!')
print ('|| Number of files found is : ' + str(listLen))
print ('|| Start the download process')
print ('-----------------------------------------------')
destination_path += '.'
pull_files = pull_s3_objects (commandList, destination_path)

if pull_files != 1:
    print ('|| Download file from S3 did not finish successfully. Exit Program')
    exit (errorCode)

endtime = datetime.now().replace(microsecond=0)
print ('-----------------------------------------------')
print ('|| Finished processing data to pull!')
print ('|| Process finished at :' + str(endtime))
print ('|| Process completed in :' + str(endtime - starttime))
print ('-----------------------------------------------')