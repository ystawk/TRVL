##################
"""
Name:
    ops_prep_files_for_trigger.py

Objectives:
    An AWS version of code to create the trigger files on local drive

Args:
   bucket_name (str, required):  Bucket Name with no slashes
   landing_folder (str, required):  landing folder from bucket - ends with slash
   inbound_folder (str, required):  inbound folder from bucket - ends with slash
   trigger_folder (str, required):  local path where automation will trigger

Returns:
    Nothing returned, check stdout messages

Raises:
   Standard errors are printed to stdout and raised
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  ttran   2019-12-17    Initial Version
#  ytawk   2023-07-25    Change logic to use paginator
#------------------------------------------------------------------------------
"""
###########################################  START SETUP
#Import needed Utilities
import argparse
import boto3
import s3Tools as s3t
import os
###########################################  END SETUP

###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-bucket_name','--bucket_name', help='Bucket Name with no slashes', required=True)
parser.add_argument('-landing_folder','--landing_folder', help='landing folder from bucket - ends with slash', required=False, default="inbound/landing/")
parser.add_argument('-inbound_folder','--inbound_folder', help='inbound folder from bucket - ends with slash', required=False, default="inbound/")
parser.add_argument('-trigger_folder','--trigger_folder', help='local path where automation will trigger', required=True)
args = parser.parse_args()

bucket_name = args.bucket_name
landing_folder = args.landing_folder
inbound_folder = args.inbound_folder
trigger_folder = args.trigger_folder
s3_trigger_subfolder = landing_folder + "triggered/"

###########################################  END ARGUMENT VALIDATION

print('||-----BEGIN-----')
print('||-------------ops_prep_files_for_trigger.py--------------||')
print('||-----')

s3 = boto3.resource('s3')
# -----  Get the List of Files in the Landing folder.
def list_s3_objects (bucket, prefix):
    try:
        s3 = boto3.client('s3')
        paginator = s3.get_paginator('list_objects_v2')
        page_iterator = paginator.paginate (Bucket=bucket, Prefix=prefix)
        List = []
        #Loop over pages
        for page in page_iterator:
            if 'Contents' in page:
                objects = page['Contents']
                for obj in objects:
                    key = obj['Key']
                    # condition to only get files in current directory and ignore subdirectories
                    if key.startswith(prefix) and key.count('/') == prefix.count('/'):
                        filename = os.path.basename(key)
                        List.append (filename)
        return List
    except Exception as e:
        errorStr = 'ERROR (execSubProcess)' + str(e)
        print(errorStr)
        raise

files = list_s3_objects (bucket_name, landing_folder)

if len (files) == 0:
    print('||   No files found to prep for automation.')
else:
    #commandPrefix = 'aws s3 mv s3://'
    for file in files:
        filename_w_folder = landing_folder + file
        new_name = s3_trigger_subfolder + file
        trigger_string = str(trigger_folder) + "/" + (file)

        # copy file to triggered folder on s
        s3t.rename_blob (bucket_name=bucket_name, blob_name=filename_w_folder, new_name=new_name)
        
        # -----  Generates a local file in the trigger folder with the same name as the file that was just moved
        if file[-3:] != 'cnt':
            open(trigger_string, 'w')
        print(('||   File (' + file + ') has been prepped for automation.'))
print('||-----END-----')