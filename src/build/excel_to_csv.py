import os
import pandas as pd
from pathlib import Path
from datetime import datetime as date
import getLoadConfig
from sys import exit

successCode = 0
errorCode = 1
## define path separator based on OS
separator = '\\' if os.name  == 'nt' else '/';

## Function to transform excel file sheets into separate csv files.
def excel_to_csv (file_name, file_path):
    try:
        print ('|| Transforming excel to CSV')
        file =  file_path + file_name
        ## New CSV file basename
        csv_files =  ''
        file_basename = file_name.split('.')[0].replace('-','').replace('  ',' ').replace(' ','_')
        file_process_date = date.now().strftime ('%Y%m%d')
        
        ## Open excel file and loop through sheets
        xls =  pd.ExcelFile(file)
        for sheet in xls.sheet_names:
            print ('|| working on sheet ' + sheet)
            csv_file = file_basename + '_' + sheet.replace(' ','') + '_' + file_process_date + '.csv'
            sheetData = pd.read_excel (xls, sheet)
            sheetData.to_csv(file_path + csv_file, index= None, header=True)
            csv_files += csv_file if csv_files == '' else ', ' + csv_file
        return csv_files
    except Exception as e:
        errorStr = 'Error creating CSV from Excel file: ' + str(e)
        print (errorStr)
        raise

## Main Section
## Local Working directory
dir = '../data/excel_to_csv'
dir = dir if dir[-1] == '/' else dir + '/'

## S3 bucket directories
s3_bucket_name = getLoadConfig.getEnv ('bucket_name')
s3_bucket_name = s3_bucket_name if s3_bucket_name[-1] == '/' else s3_bucket_name + '/'

s3_bucket_archive = getLoadConfig.getEnv ('bucket_archive')
s3_bucket_archive = s3_bucket_archive if s3_bucket_archive[-1] == '/' else s3_bucket_archive + '/'

s3_bucket_inbound = getLoadConfig.getEnv ('bucket_inbound')
s3_bucket_inbound = s3_bucket_inbound if s3_bucket_inbound[-1] == '/' else s3_bucket_inbound + '/'

landing_bucket = 's3://' + s3_bucket_name + s3_bucket_inbound
archive_bucket = 's3://' + s3_bucket_name + s3_bucket_archive

## Loop through xls and xlsx files
file_types = ('*.xls', '*.xlsx')
files = []
for file_type in file_types:
    files.extend(Path(dir).glob(file_type))

if len (files) == 0:
    print ('No Files to process. Exiting!!')
    exit (successCode)

try:
    ## Loop through the files
    for file in files:
        file = str(file)
        print ('=========================')
        print ('|| Slicing file : ' + file)
        file_path = str(Path(file).parent)
        file_path = file_path if file_path[-1] == separator else file_path + separator
        file_name = file.split(separator)[-1]
        csv_files = excel_to_csv (file_name, file_path)
        print ('|| CSV files generated are : ' + csv_files)
    
        ## Move excel file to processed directory
        cmd = 'aws s3 mv "' + file + '" "' + archive_bucket + file_name + '"'
        print ('|| code is : ' + cmd)
        cmd_result = os.system(cmd)
        if cmd_result != 0:
            print ('|| Failed to upload file to S3. Exit Program')
            exit (errorCode)
        ## Move csv file(s) to landing directory
        csv_files = csv_files.split (', ')
        for csv_file in csv_files:
            print ('|| CSV file is : ' + csv_file)
            cmd = 'aws s3 mv ' + dir + csv_file + ' ' + landing_bucket + csv_file
            print ('|| code is : ' + cmd)
            cmd_result = os.system(cmd)
            if cmd_result != 0:
                print ('|| Failed to upload file to S3. Exit Program')
                exit (errorCode)
        print ('|| slicing completed successfully !!')
except Exception as e:
        errorStr = 'Error creating CSV from Excel file: ' + str(e)
        print (errorStr)
        raise