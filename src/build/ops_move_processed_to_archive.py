#------------------------------------------------------------------------------
#  Name:
#   $Id: ops_move_processed_to_archive.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $
#
#  Purpose:  Archive data files.  Files are moved from the processed 
#            location to the archive directory.  Files that are identified
#            are marked "COMPLETED". 
#
#  Options: 
#         move_unknown_file_flg - move files not found in meta or not - DEFAULT - Y
#         move_files_by_batch_flg - move files for a batch name  - DEFAULT - N
#         batch_name - required for the move_files_by_batch_flg option
#
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-06-27    Added update to data files to "Complete" statu
#                          Added options for moving files in a batch, and
#                          if unknown files should be moved
#  Y.Tawk    2023-08-07    Use new method list_s3_objects
#  Y.Tawk    2023-08-08    Add batch_id to archive folder with batch_name.
#------------------------------------------------------------------------------
###########################################  START SETUP
#Import needed Utilities
import argparse
import datetime

#Import ETL Framework Libraries
#   ETL DB
import getSqlConfig
import getLoadConfig
#   ETL Meta Libraries
import opsLookupUtil as lkp
import opsUpdateUtil as upd

#   S3 Libaries
import s3Tools as gs

MetaEngine = getSqlConfig.MetaEngine

###########################################  END SETUP

###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-bucket_name','--bucket_name', help='Bucket Name with no slashes', required=False)
parser.add_argument('-processed_folder','--processed_folder', help='processed folder from bucket - ends with slash', required=False)
parser.add_argument('-archive_folder','--archive_folder', help='archive folder from bucket - ends with slash', required=False)
parser.add_argument('-move_unknown_file_flg','--move_unknown_file_flg', help='flag to move unknown files or not, value should be y or n', required=False)
parser.add_argument('-move_files_by_batch_flg','--move_files_by_batch_flg', help='flag to move the files in the inputed batch name, value should be y or n', required=False)
parser.add_argument('-batch_name','--batch_name', help='batch name of files to move', required=False)
args = parser.parse_args()

p_batch_name = args.batch_name

bucket_name = args.bucket_name
if bucket_name is None:
    bucket_name = getLoadConfig.getEnv('bucket_name')

processed_folder = args.processed_folder
if processed_folder is None:
    processed_folder = 'processed/'

archive_folder = args.archive_folder
if archive_folder is None:
    archive_folder = 'archive/'

move_unknown_file_flg = args.move_unknown_file_flg
if move_unknown_file_flg is None:
    move_unknown_file_flg = 'Y'
else:
    if move_unknown_file_flg.upper() != 'Y' and move_unknown_file_flg.upper() != 'N':
         print("||   ERROR: move_unknown_file_flg must be y or n, please try again.")
         exit(1)
    else:
        move_unknown_file_flg = move_unknown_file_flg.upper()

move_files_by_batch_flg = args.move_files_by_batch_flg
if move_files_by_batch_flg is None:
    move_files_by_batch_flg = 'N'
else:
    if move_files_by_batch_flg.upper() != 'Y' and move_files_by_batch_flg.upper() != 'N':
        print("||   ERROR: move_files_by_batch_flg must be y or n, please try again.")
        exit(1)
    else:
        move_files_by_batch_flg = move_files_by_batch_flg.upper()


###########################################  END ARGUMENT VALIDATION


# -----  Get the List of Files in the Landing folder.
# -----  NOTE: first record will be the folder itself (usually)...ignore it
#files = gs.get_blob_list_dataframe(bucket_name=bucket_name, prefix=processed_folder)
files = gs.list_s3_objects(bucket=bucket_name, prefix=processed_folder)
file_count = 0

if files.shape[0] == 0:
    print('||   No files found in Processed Folder.')
else:
    for index, row in files.iterrows():
        if files.fileName[index].split(processed_folder)[1] != '':
            
            filename = files.fileName[index].split(processed_folder)[1]  # -- Gets the filename
            blob_name = processed_folder + filename  # -- Makes it into a Blob for landing

            print('||   File ' + str(index) + ' of ' + str(files.shape[0] - 1))
            print('||   filename: ' + filename)
            print('||   blob_name: ' + blob_name)
            # -----  Rename within a bucket actually moves the files, since folders are part of the name

            # Lookup the Batch - ONLY "COMPLETED" Status
            batch = lkp.getCompletedBatchByFilename(MetaEngine, filename)

            if batch.shape[0] == 0 and filename[:9] == 'cdi_input':
                date_prefix = str(datetime.datetime.today().strftime('%Y%m%d'))
                new_name = archive_folder + date_prefix + '/cdi_input/' + filename
                print('||   -> Archiving: ' + filename + ' To: ' + new_name)
                gs.rename_blob(bucket_name=bucket_name, blob_name=blob_name, new_name=new_name)
                # update data file to Complete
                file_id = lkp.getFileIdByFilename(MetaEngine, filename)
                if file_id is not None:
                    print(('||   Update file_status to Complete on: ' + filename))
                    result = upd.updateDataFile(MetaEngine, file_id, file_status='COMPLETED')
                file_count = file_count + 1

            elif batch.shape[0] != 0:
                if move_files_by_batch_flg == 'N':
                    date_prefix = str(batch.end_time[0].strftime('%Y%m%d'))
                    batch_suffix = str(batch.batch_name[0].lower()) + '_' + str(batch.batch_id[0])
                    new_name = archive_folder + date_prefix + '/' + batch_suffix + '/' + filename  # -- Makes it into a Blob for inbound
                    print('||   -> Archiving: ' + filename + ' To: ' + new_name)
                    gs.rename_blob(bucket_name=bucket_name, blob_name=blob_name, new_name=new_name)
                    # update data file to Complete
                    file_id = lkp.getFileIdByFilename(MetaEngine, filename)
                    if file_id is not None:
                       print(('||   Update file_status to Complete on: ' + filename))
                       result = upd.updateDataFile(MetaEngine, file_id, file_status='COMPLETED')
                    file_count = file_count + 1

                elif move_files_by_batch_flg == 'Y':
                    if str(batch.batch_name[0].lower()) == str(p_batch_name):
                        date_prefix = str(batch.end_time[0].strftime('%Y%m%d'))
                        batch_suffix = str(batch.batch_name[0].lower()) + '_' + str(batch.batch_id[0])
                        new_name = archive_folder + date_prefix + '/' + batch_suffix + '/' + filename  # -- Makes it into a Blob for inbound
                        print('||   -> Archiving: ' + filename + ' To: ' + new_name)
                        gs.rename_blob(bucket_name=bucket_name, blob_name=blob_name, new_name=new_name)
                        # update data file to Complete
                        file_id = lkp.getFileIdByFilename(MetaEngine, filename)
                        if file_id is not None:
                           print(('||   Update file_status to Complete on: ' + filename))
                           result = upd.updateDataFile(MetaEngine, file_id, file_status='COMPLETED')
                        file_count = file_count + 1
                    else:
                        print('||   -> Skip File')
                else:
                    print('||   -> Skip File')

            else:
                # print('|| WARNING: File Not Registered to a Completed Batch') # 2018/08/27 - TT - unregistered files are archived too
                date_prefix = str(datetime.datetime.today().strftime('%Y%m%d'))
                if move_unknown_file_flg == 'Y':
                    if move_files_by_batch_flg == 'N':
                        new_name = archive_folder + date_prefix + '/unregistered/' + filename
                        print('||   -> Archiving: ' + filename + ' To: ' + new_name)
                        gs.rename_blob(bucket_name=bucket_name, blob_name=blob_name, new_name=new_name)

                        # update data file to Complete
                        file_id = lkp.getFileIdByFilename(MetaEngine, filename)
                        if file_id is not None:
                             print(('||   Update file_status to Complete on: ' + filename))
                             result = upd.updateDataFile(MetaEngine, file_id, file_status='COMPLETED')

                        file_count = file_count + 1
                    else:
                        print('||   -> Skip File')
                else:
                    print('||   -> Skip File')

if file_count == 0:
    print('||   No files found in Processed Folder.')

MetaEngine.dispose()
