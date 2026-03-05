# $Id: opsFileUtil.py 1222 2018-11-20 05:26:52Z pclc0\ttran $
import os
import re
from boto3.s3.connection import S3Connection

#   Load DB
import getLoadConfig

def moveProcessedFiles(bucket_name, filename_prefix, old_path, new_path):
    """moveProcessedFiles moves files found in search from an old location to a new one on AWS S3"""
    try:
        kmsKey = getLoadConfig.bucket_kms[0]

        search_file_pattern = '.*' + str(old_path) + "/" + str(filename_prefix)
        conn = S3Connection()
        bucket = conn.get_bucket(bucket_name)
        cmdReturnCd = ''
        numFiles = 0

        objects = [obj for obj in bucket]
        for obj in objects:
            found_file_path = str(obj.key)
            m = re.match(search_file_pattern, found_file_path)
            if m is not None:
                numFiles = numFiles + 1
                new_file_path = 's3://' + str(bucket_name) + '/' + str(new_path) + '/' + filename_prefix
                os_cmd = 'aws s3 rm ' + str(new_file_path) + ' --quiet'
                cleanupCmdReturnCd = os.system(os_cmd)

                old_full_file_path = 's3://' + bucket_name + '/' + found_file_path
                new_location = 's3://' + bucket_name + '/' + new_path + '/'
                os_cmd = 'aws s3 mv ' + old_full_file_path + ' ' + new_location
                if kmsKey is not None and kmsKey.lower() != 'none':
                    os_cmd = os_cmd + ' --sse aws:kms --sse-kms-key-id ' + kmsKey
                cmdReturnCd = os.system(os_cmd)

        if cmdReturnCd != '':
            output_dict = {"bucket_name": str(bucket_name), "filename_prefix": str(filename_prefix),
                "old_path": str(old_path), "new_path": str(new_path),
                "numFiles": numFiles, "status": "complete", "msg": 'move files complete'}

        else:
            # output_dict = {"bucket_name": str(bucket_name), "filename_prefix": str(filename_prefix),
            #                "old_path": str(old_path), "new_path": str(new_path), "numFiles": numFiles,
            #                "status": "Warning", "msg": 'No File Found'}
            error_msg = 'No File Found in {} '.format(old_path)
            raise Exception(error_msg)

        return output_dict

    except Exception as e:
        errorStr = 'ERROR (moveProcessedFiles)' + str(e)
        print(errorStr)
        raise


