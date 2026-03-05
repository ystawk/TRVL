# $Id: s3Tools.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $
"""
Name:
    s3Tools.py

Objectives:
    Help you get $h!t done in S3 using Python

Problems?:
    Contact Tam

"""
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  T.Tran    2019-06-27    Initial Version
#  Y.Tawk    2023-08-07    Use new method list_s3_objects
#------------------------------------------------------------------------------
import boto3
from io import BytesIO
from io import StringIO
import gzip
import pandas as pd
import re
from boto3.s3.transfer import TransferConfig
import botocore.exceptions
from sys import exit
import os

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'


def rename_blob(bucket_name, blob_name, new_name):
    """
    Renames a blob.

    Args:
       bucket_name (str, required):  The s3 bucket name, no s3:// and no / at the end please ex. bucket-name-here
       blob_name (str, required):  the filename including the prefix folders, ex. inbound/data/file.csv.gz
       new_name (str, required):  The new filename, including prefix folders, ex. inbound/data/NEW.csv.gz

    Returns:
        A dictionary object containing information about the process

    Raises:
       Standard errors are printed to stdout and raised
    """
    try:
        s3 = boto3.resource('s3')
        my_bucket = s3.Bucket(bucket_name)

        # Ensure that multipart uploads only happen if the size of a transfer
        # is larger than S3's size limit for nonmultipart uploads, which is 5 GB.
        GB = 1024 ** 3
        config = TransferConfig(multipart_threshold=5 * GB)

        # copy from the old blob to the new blob
        copy_source = {'Bucket': bucket_name, 'Key': blob_name}
        new_obj = my_bucket.Object(new_name)
        new_obj.copy(copy_source, Config=config)

        # delete the old blob
        s3.Object(bucket_name, blob_name).delete()

        msg = 'Blob {} has been renamed to {}'.format(blob_name, new_name)

        output_dict = {
            "bucket_name": str(bucket_name),
            "blob_name": str(blob_name),
            "new_name": str(new_name),
            "status": "complete",
            "msg": msg
        }

        return output_dict

    except Exception as e:
        errorStr = 'ERROR (rename_blob): ' + str(e)
        print(errorStr)
        raise


def print_bucket_list():
    """
    simply print out the names of the buckets

    Args:
        None
    Returns:
        A dictionary object containing information about the process

    Raises:
       Standard errors are printed to stdout and raised
    """
    try:

        s3 = boto3.resource('s3')
        for bucket in s3.buckets.all():
            print(bucket.name)

        msg = 'print complete'

        output_dict = {
            "status": "complete",
            "msg": msg
        }

        return output_dict

    except Exception as e:
        errorStr = 'ERROR (print_bucket_list): ' + str(e)
        print(errorStr)
        raise

def list_s3_objects (bucket, prefix):
    try:
        s3 = boto3.client('s3')
        paginator = s3.get_paginator('list_objects_v2')
        page_iterator = paginator.paginate (Bucket=bucket, Prefix=prefix)
        output_dict = []
        #Loop over pages
        for page in page_iterator:
            if 'Contents' in page:
                objects = page['Contents']
                for obj in objects:
                    key = obj['Key']
                    fileSize = obj['Size']
                    updated = obj ['LastModified'].replace(tzinfo=None)
                    output_dict.append ({'fileName': key, 'fileSize': fileSize, 'updated': updated})
        df = pd.DataFrame(output_dict)
        return df
    except Exception as e:
        errorStr = 'ERROR (execSubProcess)' + str(e)
        print(errorStr)
        raise
        
def get_blob_list_dataframe(bucket_name, prefix=None, printOut=None):
    """
    return a pandas dataframe of the filenames in a bucket, search for files by using prefix

    Args:
        bucket_name (str, required):  The s3 bucket name, no s3:// and no / at the end please ex. bucket-name-here
        prefix (str, optional):  search string prefix, search for files like inbound/data/file*, if None then get everything
        printOut (str, optional):  if set to YES, print to stdout

    Returns:
        A pandas dataframe containing the goods - go pandas go!

    Raises:
       Standard errors are printed to stdout and raised
    """
    try:

        s3 = boto3.resource('s3')
        bucket = s3.Bucket(bucket_name)
        output_dict = []

        for blobFile in bucket.objects.all():

            if prefix is not None:
                if re.match(prefix, blobFile.key):
                    # other attributes : http://boto3.readthedocs.io/en/latest/reference/services/s3.html#objectsummary
                    fileName = blobFile.key
                    fileSize = blobFile.size
                    updated = blobFile.last_modified
                    if printOut:
                        print(fileName)
                    output_dict.append({'fileName': fileName, 'fileSize': fileSize, 'updated': updated})
            # if prefix is None, gets everything
            else:
                fileName = blobFile.key
                fileSize = blobFile.size
                updated = blobFile.last_modified
                if printOut:
                    print(fileName)
                output_dict.append({'fileName': fileName, 'fileSize': fileSize, 'updated': updated})

        df = pd.DataFrame(output_dict)
        return df

    except Exception as e:
        errorStr = 'ERROR (get_blob_list): ' + str(e)
        print(errorStr)
        raise


def read_s3_file(bucket_name, blob_name, print_lines=False, encoding = 'utf-8'):
    """
    reading a file from s3 in python

    Args:
       bucket_name (str, required):  The s3 bucket name, no s3:// and no / at the end please ex. bucket-name-here
       blob_name (str, required):  the filename including the prefix folders, ex. inbound/data/file.csv.gz

    Returns:
        A dictionary object containing information about the process

    Raises:
       Standard errors are printed to stdout and raised

    """
    try:
        s3 = boto3.resource('s3')
        obj = s3.Object(bucket_name, blob_name)

        if blob_name[-3:].upper() != '.GZ':
            content = obj.get()["Body"].read().decode(encoding=encoding, errors='replace')
        else:
            content = obj.get()["Body"].read()
            content = gzip.GzipFile(fileobj=BytesIO(content), mode='rb').read().decode(encoding=encoding,
                                                                                       errors='replace')

        # # content is one very long string, split on newline to read by line
        # lines = content.split('\n')
        #
        # # stripping empty space, blank lines
        # lines = [x.strip() for x in lines]
        #
        # # rkadiyala : only one empty record is coming out of split above with limited tries, put in a while in case multiple new lines are
        # # encountered. Once we feel like there is only one at the end, we can remove the while and decrement the count.
        # while True:
        #     try:
        #         lines.pop(lines.index(''))
        #     except ValueError:
        #         break
        #
        # if print_lines:
        #     for row in lines:
        #         print(row)
        #
        #
        # n = len(lines)

        n = content.count("\n")

        output_dict = {
            "bucket_name": bucket_name,
            "blob_name": blob_name,
            "line_count": n,
            "status": "complete",
            "msg": 'read_s3_file {} has {} records'.format(blob_name, n)
        }

        return output_dict

    except Exception as e:
        errorStr = 'ERROR (read_s3_file): ' + str(e)
        print(errorStr)
        raise


def export_dataframe_to_s3(bucket_name, full_blob_name, dataframe, index=False, header=False, delimiter='|'):
    """
       create a file from dataframe data

       Args:
            bucket_name (str, required):  The s3 bucket name, no s3:// and no / at the end please ex. bucket-name-here
            blob_name (str, required):  the filename, including the prefix folders but not filetype , no / on the front, ex. outbound/testfile
            dataframe (dataframe, required):  dataframe to be exported
            index (Boolean, optional):  default False. Write row names (index) from dataframe into file if True
            header (Boolean, optional) : default False. Write out the column names if True
            delimiter (character, optional):  default '|'. Field delimiter for the output file.

       Returns:
           A dictionary object containing information about the process

       Raises:
          Standard errors are printed to stdout and raised
    """
    try:
        client = boto3.client('s3')

        # stream datafrom into a buffer
        csv_buffer = StringIO()
        dataframe.to_csv(csv_buffer, index=index, header=header, sep=delimiter)

        # reset stream position
        csv_buffer.seek(0)
        # create binary stream
        gz_buffer = BytesIO()

        # compress string stream using gzip
        with gzip.GzipFile(mode='w', fileobj=gz_buffer) as gz_file:
            gz_file.write(bytes(csv_buffer.getvalue()))

        # write stream to S3
        _ = client.put_object(Bucket=bucket_name, Key=full_blob_name, Body=gz_buffer.getvalue())

        msg = 'Dataframe has been export to to {}/{}'.format(bucket_name, full_blob_name)

        output_dict = {
            "bucket_name": str(bucket_name),
            "full_blob_name": str(full_blob_name),
            "status": "complete",
            "msg": msg}

        return output_dict

    except Exception as e:
        errorStr = 'ERROR (export_dataframe_to_s3): ' + str(e)
        print(errorStr)
        raise


def download_s3_file(bucket_name, blob_name, download_location=None, download_filename=None):
    """
       download a file from s3 to a local directory

       Args:
            bucket_name (str, required):  The s3 bucket name, no s3:// and no / at the end please ex. bucket-name-here
            blob_name (str, required):  the filename, including the prefix folders but not filetype , no / on the front, ex. outbound/testfile
            download_location (str, required): the downloaded path on local host(exclude the filename), ex. /data/path
            download_filename (str, optional): the new file name after being downloaded; the file's name remains the same if this is None

       Returns:
           A dictionary object containing information about the process

       Raises:
          Standard errors are printed to stdout and raised
    """
    try:
        if bucket_name is None:
            print('bucket_name argument is required')
            exit(InvalidArgsCode)
        if blob_name is None:
            print('blob_name argument is required')
            exit(InvalidArgsCode)

        # setting default values #################
        if download_location is None:
            download_location = os.getcwd()
        # get the original file name if none is set for download_filename
        if download_filename is None:
            download_filename = blob_name.split('/')[-1]

        # clean#################
        # clean: "/sub_dir/blob_name.txt" becomes "sub_dir/blob_name.txt"
        if blob_name[0] == '/':
            blob_name = blob_name[1:]
        # clean: "local_dir_a/local_dir_b/" becomes "local_dir_a/local_dir_b"
        download_location = os.path.abspath(download_location)

        # prep#################
        # ex: /data/path/file.txt
        full_download_file_path = os.path.join(download_location, download_filename) # work for both windows + linux
        # full_download_file_path = download_location + "/" + download_filename

        # download file
        s3 = boto3.resource('s3')
        my_bucket = s3.Bucket(bucket_name)
        my_bucket.download_file(blob_name, full_download_file_path)

        # return message
        msg = blob_name + ' has been downloaded to :' + full_download_file_path

        output_dict = {
            "bucket_name": str(bucket_name),
            "blob_name": str(blob_name),
            "status": "complete",
            "msg": msg}

        return output_dict

    except botocore.exceptions.ClientError as e:
        if e.response['Error']['Code'] == "404":
            print("ERROR (download_s3_file): The object " + blob_name + " does not exist on s3.")
            raise
        else:
            raise

    except Exception as e:
        errorStr = 'ERROR (download_s3_file): ' + str(e)
        print(errorStr)
        raise


def upload_file_to_s3(source_file_location, bucket_name, upload_blobname=None):
    """
       download a file from s3 to a local directory

       Args:
            source_file_location (str, required): the full local file path including the filename, ex. /data/path/testfile.txt
            bucket_name (str, required):  The s3 bucket name, no s3:// and no / at the end please ex. bucket-name-here
            upload_blobname (str, required):  the final filename on s3, including the prefix folders but not filetype , no / on the front, ex. inbound/testfile.txt

       Returns:
           A dictionary object containing information about the process

       Raises:
          Standard errors are printed to stdout and raised
    """
    try:
        if source_file_location is None:
            print('source_file_location argument is required')
            exit(InvalidArgsCode)
        if bucket_name is None:
            print('bucket_name argument is required')
            exit(InvalidArgsCode)
        if not os.path.isfile(source_file_location):
            print('{} is not a valid file location'.format(source_file_location))
            exit(InvalidArgsCode)

        # default value setting
        if upload_blobname is None:
            upload_blobname = os.path.basename(source_file_location)

        # clean: "/sub_dir/blob_name.txt" becomes "sub_dir/blob_name.txt"
        if bucket_name[0] == '/':
            bucket_name = bucket_name[1:]
        if bucket_name[-1] == '/':
            bucket_name = bucket_name[:-1]

        s3 = boto3.resource('s3')
        my_bucket = s3.Bucket(bucket_name)
        # upload file
        my_bucket.upload_file(source_file_location, upload_blobname)

        # return message
        msg = source_file_location + ' has been uploaded to :' + upload_blobname

        output_dict = {
            "source_file_location": str(source_file_location),
            "bucket_name": str(bucket_name),
            "upload_blobname": str(upload_blobname),
            "status": "complete",
            "msg": msg}

        return output_dict

    except Exception as e:
        errorStr = 'ERROR (upload_file_to_s3): ' + str(e)
        print(errorStr)
        raise


def new_s3_file_from_string(bucket_name, blob_name, string_text):
    """
    create a new file on s3 and place the string in it

    Args:
       bucket_name (str, required):  The s3 bucket name, no s3:// and no / at the end please ex. bucket-name-here
       blob_name (str, required):  the filename including the prefix folders, ex. inbound/data/file.csv.gz
       string_text (str, required):  The new content of the new file

    Returns:
        A dictionary object containing information about the process

    Raises:
       Standard errors are printed to stdout and raised
    """
    try:
        s3_client = boto3.client('s3')
        s3_client.put_object(Body=str(string_text), Bucket=bucket_name, Key=blob_name)
        msg = 'Upload to {} {} complete'.format(bucket_name, blob_name)

        output_dict = {
            "bucket_name": str(bucket_name),
            "blob_name": str(blob_name),
            "string_text": str(string_text),
            "status": "complete",
            "msg": msg
        }

        return output_dict

    except Exception as e:
        errorStr = 'ERROR (new_s3_file_from_string): ' + str(e)
        print(errorStr)
        raise
